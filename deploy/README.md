# 2 GB Linux 共享主机部署

使用现有 Nginx 处理 HTTPS，systemd 直接启动一个 Node 进程。首页为 `https://xxx.xxx.com/`，管理面板为 `https://xxx.xxx.com/manager`。默认只监听 `127.0.0.1:9999`，无需对外开放新端口。网站与管理面板同时启动，服务停止后请用 SSH 排查。

## 1. 选择一个项目目录

项目可以放在任意允许服务账号访问的持久目录。本文的相对路径都从项目根目录开始。程序根据自身位置查找文件，安装脚本自动将项目实际路径写入 systemd。无需设置状态目录环境变量。

```text
项目根目录/
├── deploy/           管理页面、配置模板和安装脚本
├── scripts/          服务和更新程序
├── node_modules/     构建依赖
├── dist/             初始网站
└── data/             私有运行数据，Git 忽略
    ├── account.json  管理员用户名及密码摘要
    ├── setup-code    首次设置前存在
    ├── current       当前版本指针
    ├── a/、b/        轮换的网站版本
    └── source/       更新时的临时源码，完成后清理
```

系统中只需按常规注册 systemd 服务和 Nginx 站点。系统配置、证书和 journald 日志仍由主机管理。不要把整个项目目录作为 Nginx 的静态根目录。

**从 Git 安装**时，将下方示例路径替换成部署账号有写权限的目录。仓库需要包含本版部署脚本。已有本地仓库可直接进入项目根目录。

```sh
git clone --depth=1 --branch main https://github.com/RaSteaks/roadbike-anatomy.git "$HOME/sites/roadbike"
cd "$HOME/sites/roadbike"
```

**从安装包安装**时，在服务器新建一个目录并解压。初始包已包含 dist，无需 GitHub 即可启动。

```sh
mkdir -p "$HOME/sites/roadbike"
cd "$HOME/sites/roadbike"
tar -xzf "$HOME/roadbike-managed.tar.gz"
```

如需自行打包，在开发机项目根目录执行。只打包所列文件，避免把 data 中的账号信息发出去。

```sh
npm ci
npm run validate
npm run build
COPYFILE_DISABLE=1 tar -czf deploy/roadbike-managed.tar.gz \
  dist package.json package-lock.json vite.config.ts \
  scripts/server.mjs scripts/manager.mjs scripts/manager-account.mjs deploy/manager.html \
  deploy/install-service.sh deploy/roadbike.service deploy/roadbike.conf deploy/README.md LICENSE
scp deploy/roadbike-managed.tar.gz 用户名@服务器IP:~/
```

## 2. 在 Linux 上注册服务

需要系统级 Node 22.12 以上的 22.x 版本、npm 10、Git、CA 证书、Bash、systemd 和已有的 Nginx。先在选定的项目目录检查环境和资源。

```sh
env PATH=/usr/local/bin:/usr/bin:/bin node -v
npm -v
git --version
systemctl --version
ss -ltn 'sport = :9999'
free -h
df -h .
```

如 9999 已占用，改用空闲端口，同步修改服务模板的 PORT、Nginx 上游地址和检查命令。建议为项目、两份网站版本及编译过程预留至少 1 GiB 磁盘空间。

已有旧版服务时请先阅读第 7 节，在注册新版服务前停止旧服务。

在服务器的项目根目录用部署账号安装依赖。只有首次从源码部署且没有初始网页时才需执行 Vite 构建。

```sh
umask 022
npm ci --omit=dev --ignore-scripts --no-audit --no-fund
if [ ! -f dist/index.html ]; then
  GOMAXPROCS=1 node --max-old-space-size=224 node_modules/vite/bin/vite.js build --configLoader runner
fi
bash deploy/install-service.sh --print
bash deploy/install-service.sh
```

[安装脚本](install-service.sh) 使用固定的低权限系统用户 roadbike，首次安装时自动创建。它创建权限为 0700 的 data 目录，按当前项目的真实路径生成 `/etc/systemd/system/roadbike.service` 并重新载入 systemd。不要把包含占位符的模板直接复制到 /etc。脚本不会启动服务。

服务用户需能进入所有父目录并读取程序、依赖和 dist。若使用私有主目录且脚本提示无法访问，可用 ACL 仅授予路径通行权限。下面的命令对应上述示例，需已安装 setfacl 并已创建 roadbike 用户。按实际情况只调整需要的父目录，然后再次执行安装脚本。

```sh
sudo setfacl -m u:roadbike:--x "$HOME" "$HOME/sites"
bash deploy/install-service.sh
```

旧版已有账号或网站版本时，先按第 7 节迁移再启动。新安装直接执行以下命令。首页和模型应返回 200，未登录的状态接口应返回 401。

```sh
sudo systemctl enable --now roadbike
sudo systemctl status roadbike --no-pager
curl -fIsS --retry 5 --retry-connrefused --retry-delay 1 http://127.0.0.1:9999/
curl -fIsS http://127.0.0.1:9999/models/bike.glb
curl -IsS http://127.0.0.1:9999/manager/status
```

## 3. 接入 Nginx

将域名解析到服务器并准备好证书。只修改这个域名的站点配置。已有同域名的 HTTPS server 块时，保留证书和 HTTP 到 HTTPS 的跳转，把该站点内的旧静态规则替换成以下代理。不要添加重复的 server 块。确保上游代理或 CDN 不缓存 /manager 及子路径，保留 Cookie 和 Set-Cookie，不对管理接口放开跨域访问。只通过 HTTPS 登录。

```nginx
location / {
    proxy_pass http://127.0.0.1:9999;
    proxy_http_version 1.1;
    proxy_cache off;
    proxy_set_header Host $host;
    proxy_set_header Connection "";
}
```

如果是新增域名且已启用 conf.d，可单独安装 [roadbike.conf](roadbike.conf)，修改两处域名和证书路径。主机未启用 IPv6 时，移除两行 [::] 监听。

```sh
sudo install -m 0644 deploy/roadbike.conf /etc/nginx/conf.d/roadbike.conf
sudoedit /etc/nginx/conf.d/roadbike.conf
```

检查配置通过后再平滑加载。登录页返回 200，未登录时的状态接口返回 401。

```sh
sudo nginx -t && sudo systemctl reload nginx
curl -fIsS https://xxx.xxx.com/
curl -IsS https://xxx.xxx.com/manager
curl -IsS https://xxx.xxx.com/manager/status
```

## 4. 启动后设置管理员

首次启动时没有默认账号或密码。在服务器终端读取一次性设置码。初始化完成前重启服务会生成新码。请勿把设置码放到公开网页、日志或仓库。

```sh
sudo cat ./data/setup-code
```

访问 `https://xxx.xxx.com/manager`，输入设置码，自行填写管理员账号和密码。账号可用 3–32 个字母、汉字、数字、点、下划线或连字符，密码使用 12–128 个字符。创建成功后设置码失效并删除，服务仅保存用户名、盐和 scrypt 密码摘要。更新网站和重启服务均保留账号。

登录后点击“修改账号”，输入当前密码、新账号和新密码即可保存。只修改用户名时可再次填写原密码。单个管理员同时保留一个会话，最长 12 小时，重新登录、修改账号、退出或重启服务都会让旧会话失效。浏览器需要 HTTPS 才会发送安全 Cookie。

输错密码后需等 1.5 秒再试。成功登录过的浏览器会被记住 180 天，它的等待单独计算，别处连续输错密码时仍可登录；没登录过的浏览器共用一个等待。这个记号本身不能代替密码。服务最多记住 8 个浏览器，修改账号后只保留当前这一个。

忘记密码时，在服务器上停止本项目并备份账号文件，重新启动后使用新的设置码。网站版本不受影响。

```sh
sudo systemctl stop roadbike
sudo mv ./data/account.json "./data/account.backup-$(date +%s)"
sudo systemctl start roadbike
sudo cat ./data/setup-code
```

## 5. 从 main 更新和恢复

面板通过 HTTPS 匿名读取公开仓库 `RaSteaks/roadbike-anatomy` 的 main 分支，无需发布分支、Actions 或 GitHub 令牌。换用其他公开仓库时，修改 [manager.mjs](../scripts/manager.mjs) 中的 repository。请只部署可信代码。

面板每 10 秒刷新，显示进程运行时长、Node 常驻内存、当前 main 提交和本次启动后的更新结果。初始包没有分支版本号，首次更新会完整拉取。

1. 运行 `npm run validate` 和 `npm run build` 检查改动，推送到 main。
2. 在 /manager 点击“拉取并更新”。提交未变时只查询版本号。发现新提交时浅克隆到临时目录，使用已安装的 Vite 工具和配置编译。一次只运行一个更新，期间可关闭面板。
3. 服务检查首页、入口脚本、样式、关键模型和预览后切换网站。无需重启 Node 或 Nginx。拉取、构建或校验失败时保留当前版本，详情见日志。

在线更新覆盖前端、内容和模型。服务器不运行下载的 npm 脚本。若 package-lock.json 与安装包不一致，更新将停止并保留旧版。依赖锁、Vite 配置、管理程序或服务单元变更时，按前两节重新打包安装，重启后再点一次更新。

## 6. 资源限制与排查

[服务模板](roadbike.service) 使用专用 roadbike 账号，服务对项目只有 data 子目录可写。建议在支持 cgroup v2 的主机上先用 MemoryHigh=384M、MemoryMax=512M、CPUQuota=50%（半个 CPU 核心）和 Nice=5。内存限额覆盖 Git、Vite 子进程和计入该服务的文件缓存，面板数值仅为 Node RSS。限额没有预留内存。请结合其他项目负载和实际更新峰值调节，达到硬限制可能触发系统终止进程。详见 [systemd 资源控制](https://man7.org/linux/man-pages/man5/systemd.resource-control.5.html) 和 [文件系统访问权限](https://man7.org/linux/man-pages/man5/systemd.exec.5.html)。

```sh
sudo systemctl show roadbike -p ActiveState -p MemoryCurrent -p MemoryPeak -p MemoryHigh -p MemoryMax -p CPUQuotaPerSecUSec
sudo journalctl -u roadbike -n 80 --no-pager
```

遇到 502 先检查本机端口，再看 Nginx 日志和系统访问控制。若已发布的网页有问题，可修复 main 后重新发布。要立即恢复**初始安装包**，先停止本项目，再移走版本指针并启动。此操作保留管理员账号。

```sh
sudo systemctl stop roadbike
sudo mv ./data/current "./data/current.backup-$(date +%s)"
sudo systemctl start roadbike
```

更换安装包后如仍保留 current，重启时将沿用先前激活的网页版本。


## 7. 移动目录或迁移旧版

**移动整个项目**时，先执行 `sudo systemctl stop roadbike`，连同 data 一起移动项目目录，保留属主和权限。进入新目录，运行 `bash deploy/install-service.sh` 和 `sudo systemctl start roadbike`。只移动文件不会自动更新已注册的绝对路径。备份时请包含 data，避免执行会清除未跟踪文件的 Git 清理命令。

**从旧的双目录版本迁移**时，先停止旧服务，再按第 1、2 节准备新目录及服务账号，暂不启动。旧版本使用动态用户，务必在安装新服务前执行停止命令。确认新 data 为空后从项目根目录执行以下命令。旧目录末尾的 `/.` 用于复制实际内容，包括旧 systemd 状态目录指向的文件。

```sh
sudo cp -a /var/lib/roadbike/. ./data/
sudo chown -R roadbike:"$(id -gn roadbike)" ./data
sudo chmod 0700 ./data
sudo systemctl enable --now roadbike
sudo systemctl status roadbike --no-pager
```

登录面板核对账号和当前版本。迁移命令保留旧数据作为备份，新服务只读取项目内的 data。若使用旧版固定密码且没有 account.json，请按第 4 节初始化。
