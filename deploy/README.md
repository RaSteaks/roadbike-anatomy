# 阿里云 Linux 部署

网站使用 Node.js 直接启动。Vite 在进程启动时把前端编译到内存，GLB 和 PNG 从 `public/` 按需读取。无需提前执行 `npm run build`，也无需安装 Blender。服务没有管理接口、仓库凭据或自动拉取任务。

## 1. 准备运行目录

以下示例使用同一台 Linux 主机上的 Nginx 和 systemd，网站目录为 `/opt/roadbike-anatomy`，服务端口为 `127.0.0.1:9999`。建议系统安装 Node.js 22.12 以上的 22.x 版本和 npm 10。先检查系统路径中的 Node 版本。

```sh
env PATH=/usr/local/bin:/usr/bin:/bin node -v
npm -v
```

服务使用 systemd 的临时低权限账号，无法读取个人主目录。请使用系统级 Node，保证服务对项目文件有读取权限、对目录有进入权限。

**从运行包安装**。在本机将 `roadbike-server.tar.gz` 通过 SFTP 或 SCP 上传到登录账号的主目录。例如在下载目录执行以下命令，将用户名与 IP 换成实际值。

```sh
scp roadbike-server.tar.gz 用户名@服务器IP:~/
```

在服务器上首次安装时执行以下命令。请选择新目录，不要覆盖已有的 Git 工作区。

```sh
umask 022
sudo mkdir /opt/roadbike-anatomy &&
  sudo chown "$(id -un)" /opt/roadbike-anatomy &&
  tar -xzf "$HOME/roadbike-server.tar.gz" --strip-components=1 -C /opt/roadbike-anatomy
```

**从 Git 安装**。如果要用 Git 手动更新，先将包含 `scripts/server.mjs` 和本目录配置的改动提交并推送至你自己的仓库。用部署账号将该版本克隆到 `/opt/roadbike-anatomy`。运行包没有 `.git` 目录，这两种安装方式选一种即可。

## 2. 启用后台服务

以下命令在服务器上执行。已在前台运行 `npm start` 时，先用 Ctrl+C 退出，避免端口冲突。

```sh
cd /opt/roadbike-anatomy
umask 022
npm ci --omit=dev
npm run test:server
sudo install -m 0644 deploy/roadbike.service /etc/systemd/system/roadbike.service
sudo systemctl daemon-reload
sudo systemctl enable --now roadbike
sudo systemctl status roadbike --no-pager
curl -fIsS --retry 10 --retry-connrefused --retry-delay 1 http://127.0.0.1:9999/
curl -fIsS http://127.0.0.1:9999/models/bike.glb
```

两个请求都应返回 HTTP 200，模型的 Content-Type 应为 `model/gltf-binary`。systemd 直接运行与 `npm start` 相同的 Node 入口，开机自启，异常退出后等待 5 秒重试。关闭 SSH 窗口不影响网站。

## 3. Nginx 反向代理

下文以 `roadbike.example.com` 为例。请将配置和验证命令中的示例域名换成你的实际域名，并将域名解析到云服务器。确认阿里云安全组允许网站所用的 80、443 端口。9999 只供同机 Nginx 使用，无需在安全组中开放。

**已有此域名的站点**。保留原来的 80 跳转和 443 证书配置。备份原配置，把此域名下的 `root`、`try_files` 和单独处理 `/assets/`、`/models/`、`/previews/` 的静态文件规则替换为以下代理。不要添加第二个同域名的 server 块。

```nginx
location / {
    proxy_pass http://127.0.0.1:9999;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header Connection "";
}
```

**新增站点**。如 Nginx 的 `http` 已包含 `/etc/nginx/conf.d/*.conf`，可以将 [roadbike.conf](roadbike.conf) 安装到该目录。启用前，替换两处 `server_name` 和证书链、私钥的路径。HTTP 跳转会使用对应的 `server_name`。私钥只保存在服务器，不放入站点或 Git 仓库。若主机未启用 IPv6，移除示例里两条 `[::]` 监听。

```sh
sudo install -m 0644 deploy/roadbike.conf /etc/nginx/conf.d/roadbike.conf
sudoedit /etc/nginx/conf.d/roadbike.conf
```

两种方式都要先检查配置，再加载。以下命令适用于由 systemd 管理的 Nginx。

```sh
sudo nginx -t && sudo systemctl enable --now nginx && sudo systemctl reload nginx
curl -fIsS https://roadbike.example.com/models/bike.glb
```

如果返回 502，先用第 2 步的本机地址检查服务，并查看 `sudo journalctl -u roadbike -n 80 --no-pager`。如果本机正常，检查代理端口、Nginx 错误日志和系统的访问控制策略。

## 4. 手动更新

**Git 工作区**从当前跟踪分支更新。生产依赖安装及服务测试成功后再重启。

```sh
cd /opt/roadbike-anatomy
umask 022
git pull --ff-only && npm ci --omit=dev && npm run test:server && sudo systemctl restart roadbike
```

**运行包**更新时先将新包解压到相邻的新目录，安装依赖并通过 `npm run test:server`。保留旧目录作为备份，把新目录换到 `/opt/roadbike-anatomy` 后执行 `sudo systemctl restart roadbike`。重启期间会有短暂中断，完成后重复第 2 步的两个 HTTP 请求。

只有更改服务配置时才需重新安装 [roadbike.service](roadbike.service) 并执行 `sudo systemctl daemon-reload`。更新网页不需要重载 Nginx。修改监听端口时请同时更新这两个服务的端口配置。
