# 新闻中转（可选）

在中国大陆的网络里，BBC、Guardian、NPR、半岛、德国之声、纽约时报中文网和 Google 翻译大多连不上。如果你有一台能访问这些网站的服务器，可以在上面运行 `relay.py`，让平板在直连失败时改走这台服务器。

- 应用先直连；8 秒没有回应、连接被切断或网站拒绝访问（403/451）时才走中转。之后 30 分钟内，这个网站直接走中转。
- 只中转 `relay.py` 里 `SITES` 列出的网站（要和 `app/ui/News.js` 的 `RELAYED` 一致）。你自己添加的 OPDS 书库不会经过中转。
- 需要密钥才能使用，不记录访问日志。
- 地址和密钥只保存在平板的 `~/.local/share/rmnews/relay.txt`。没有这个文件时，应用全部直连。

## 安装

服务器需要 Python 3.8+、nginx 和一个有 HTTPS 证书的域名。

1. 复制文件：`relay.py` → `/opt/rmnews-relay/`，`rmnews-relay.service` → `/etc/systemd/system/`，`nginx.conf` → `/etc/nginx/snippets/rmnews-relay.conf`。
2. 生成密钥：

   ```bash
   (umask 077; python3 -c 'import secrets; print("TOKEN=" + secrets.token_urlsafe(32))' > /etc/rmnews-relay.env)
   ```

3. 在 HTTPS 的 `server` 段里加一行 `include /etc/nginx/snippets/rmnews-relay.conf;`，然后启动：

   ```bash
   systemctl daemon-reload && systemctl enable --now rmnews-relay && nginx -t && systemctl reload nginx
   ```

4. 在平板上写入地址（末尾是密钥），重新打开应用后生效：

   ```bash
   ssh remarkable 'echo "https://你的域名/lightread/rm/你的密钥/" > /home/root/.local/share/rmnews/relay.txt'
   ```

停用：删除平板上的 `relay.txt`。更换密钥：修改 `/etc/rmnews-relay.env`，运行 `systemctl restart rmnews-relay`，再更新 `relay.txt`。
