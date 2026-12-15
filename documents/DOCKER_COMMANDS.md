# docker常用命令

## pull 拉镜像
```
docker pull docker.io/library/nginx:latest

docker.io： 镜像域名
library： 作者名字
nginx： 镜像名字
latest： 版本
```

## docker中转站 registry-mirrors
```json
{
    "xxxx":  "xxxxxxxx",
    "registry-mirrors":[
        "https://docker.m.daocloud.io",
        "https://docker.1panel.live",
        "https://hub.rat.dev"
    ]
}
```
## 列出全部镜像
```
docker images
```

## rm 命令
```
# 删除镜像
docker rmi xxxxx

#删除容器
docker rm xxxx

# 强制删除
docker rm -f xxxx
```

## ps命令
```
# 正在运行中的容器
docker ps

# 全部容器
docker ps -a
```

## 容器创建， 但不启动
```text
docker create xxx容器名
```

## 容器启动 / 停止
```text
# 启动
docker start xxxx容器名或者ID

# 停止
docker stop xxxx容器名或者ID

# 容器分析 （比如命令，参数，端口映射，挂载卷）
docker inspect xxx容器名
```

## logs 命令
```text
# 查看容器日志
docker logs xxx容器名
docker logs xxx容器名 -f # 滚动查看日志
```

## exec命令
```text
# 容器内执行 linux命令
docker exec xxxx容器名或者ID linux命令

# 容器内，获得一个交互式命令行环境
docker exec -it xxxx容器名或者ID /bin/sh
```

## volume 命令
```text
# 创建挂载卷
docker volume create xxxx

# 查看挂载卷在宿主机的位置
docker volume inspect xxxx
返回示例：
[
    {
        "CreatedAt":"2025-06-22T23:36:52+08:00"
        "Driver": "local",
        "Labels": null,
        "Mountpoint":"/var/lib/docker/volumes/nginx_html/_data",
        "Name":"xxxxx挂载卷的名字",
        "Options": null,
        "Scope":"local"
    }
]

# 所有已创建的卷
docker volume list

# 删除指定卷
docker volume rm xxxx卷名字

# 删除所有没有被任何容器使用的卷
docker volume prune -a
```

## run 命令
```text
# 直接运行
docker run xxxx

# 后台运行， 不打印日志在控制台
docker run -d xxxx

# 给容器起一个自定义名字 （这个名字在宿主机上必须唯一）
docker run -d --name xxx自定义名字 镜像名

# 进入容器，进行交互
docker run -it xxxx

# 容器停止时就删除掉
docker run --rm xxxx

# 指定映射端口运行，9527是宿主机端口， 80是docker容器内的端口
docker run -p 9527:80 xxx

# 挂载卷（绑定挂载） 容器不会把初始文件同步到宿主机目录
docker run -v 宿主机目录:容器内目录 xxxx

# 挂载卷（命名卷挂载）容器**会**把初始文件同步到卷的真实目录下
docker run -v 卷的名字:容器内目录 xxxx

# 给容器设置环境变量
docker run -e PARAM_XXXX=xxxx

# 让容器加入子网
docker run --network 子网名字

# 容器停止时的重启策略  --restart 
#    always：立即重启
#    unless-stopped： 手动停止的容器不会尝试重启
docker run -d --restart always xxx镜像名
```

## network
```text
# 创建子网
docker network create network1子网名字

# 展示出所有docker网络
docker network list

# 删除自己创建的子网
docker network rm xxxx子网名
```

# docker的网络模式
```text
# bridge桥接模式: 容器都在子网内， 各自有自己的内网ip
# host模式：docker容器直接共享宿主机的网络， 容器直接使用宿主机的IP地址， 无需-p端口映射，服务直接运行在宿主机的端口上
# none模式：不联网
```


# Dockerfile
```docker
# 选一个基础镜像
FROM python:3.12-slim
# 切换到镜像内的一个目录， 作为工作目录
WORKDIR /app
# 把当前目录的代码文件， 拷贝到工作目录 （第一个.:当前宿主机的目录，第二个.:容器的工作目录）
COPY . .
# 在镜像里执行命令
RUN pip install -r requirements.txt
# 提供服务的端口
EXPOSE 8000
# 容器运行时的默认启动命令， 与CMD类似的是ENTRYPOINT（优先级更高）
CMD ["python", "main.py"]
```

## build命令
```text
docker build -t [自己的用户名/]给镜像起的名字:[版本号] .
[自己的用户名/]: 可选， 可以不写， 推送到docker hub就要写
[版本号]: 可选， 可以不写
.: 在当前目录构建
```

# docker hub
```commandline
docker login
docker push 自己的名字/镜像名
```

# Docker Compose
```docker
# 启动compose文件里所有容器
docker compose up -d
# 指定文件， 启动compose文件里所有容器
docker compose -f /path/file.yaml up -d
# 启动所有容器
docker compose start
# 停止所有容器
docker compose stop
# 停止并删除容器
docker compose down
```
```yaml
# 同一个compose文件里的所有容器会自动加入同一个子网
# depends_on指定启动顺序
services:
    my_mongodb:
        image: mongo
        environment:
            MONGO_INITDB_ROOT_USERNAME: name
            MONGO_INITDB_ROOT_PASSWORD: password
        volumes:
            - /my/datadir:/data/db
    my_mongodb_express:
        image: mongo-express
        ports:
            - 8081:8081
        environment:
            ME_CONFIG_MONGODB_SERVER: my_mongo
            ME_CONFIG_MONGODB_ADMINUSERNAME: name
            ME_CONFIG_MONGODB_ADMINPASSWORD: pass
        depends_on:
            - my_mongodb
```