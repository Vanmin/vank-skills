# Gin 服务初始化模板

| 项 | 值 |
| --- | --- |
| revision | r6 |
| 日期 | 2026-12-22 |
| 范围 | 新建 Gin 服务的目录、启动顺序、请求链路、Mongo / Postgres / Redis |
| 状态 | 通用模板 |

`vk-gin-init` 默认生成轻量骨架，注册 `GET /api/v1/greet` 示例。所选存储只生成目录和示例配置，Postgres 还会生成迁移目录。生成阶段不连接数据库。

下文是后续扩展服务时的架构参考。需要接入存储时，可按 `config → logger → 存储 → job → router` 启动，按 `middleware → handler → service → model` 处理请求。仅连接实际启用的依赖，根据服务的可用性要求决定连接检查失败后的处理方式。

## 变更记录

| 日期 | revision | 说明 |
| --- | --- | --- |
| 2026-11-26 | r1 | 初稿。包含目录、启动顺序、请求链路和三种存储。 |
| 2026-11-26 | r2 | 改成通用生成模板。去掉具体项目名和已有业务功能，只保留架构约定。 |
| 2026-11-26 | r3 | 保留 `handler`、`service`、`model`。入口改为 `cmd/server`，配置拆到 `configs/` 与 `internal/config`，HTTP 外壳放到 `httpserver`，日志放到 `internal/logger`。 |
| 2026-11-27 | r4 | 路由表放到 `internal/router`，由 `InitRouter` 注册。`handler` 只处理请求。 |
| 2026-11-27 | r5 | 请求和响应结构放到 `internal/params`，与 `model` 同级。`handler` 和 `service` 共同引用。 |
| 2026-12-22 | r6 | 区分默认生成内容与后续扩展时的架构约定。 |

## 目录

模块名用服务自己的 Go module path。下面的 `service/` 只表示仓库根目录。

```text
service/
├── cmd/server/main.go
├── go.mod
├── configs/
│   ├── config.yaml            # 本地运行配置，不进 Git
│   └── config.example.yaml
├── migrations/                # Postgres SQL。先写迁移，再写表
├── docs/*.http                # 每个端点一个可执行示例
└── internal/
    ├── config/
    ├── logger/
    ├── httpserver/            # gin、middleware、统一响应、错误码
    ├── router/                # 创建引擎并注册路由
    ├── handler/               # 绑定参数、调用 service、写响应
    ├── service/               # 超时、幂等、业务；唯一允许访问存储的业务层
    ├── params/
    │   ├── req/
    │   └── res/
    ├── model/
    │   ├── mongo/
    │   ├── postgres/
    │   └── redis/
    └── job/                   # 只负责启动和停止
```

`internal` 的第一层就这些目录。资源变多时，在 `handler/`、`service/`、`params/req`、`params/res` 里按资源加文件，在 `model/postgres`、`model/mongo`、`model/redis` 里加对应的访问代码。

依赖方向固定为 `router → handler → service → model`。`handler` 和 `service` 都引用 `internal/params`。`params` 不引用 `handler`、`service` 或 `model`。handler 不 import 数据库驱动。`router` 调用 `httpserver.New` 拿到引擎，再把 `handler` 的方法挂到路由上。

包名使用小写单词，导出标识符使用 PascalCase。资源路由用复数 kebab-case，例如 `/api/v1/items`。路径参数使用 `:itemId`。JSON 字段使用 `snake_case`。`items` 是占位资源，生成项目时换成真实资源名。

## 启动流程示例（启用全部三种存储）

进程监听 `SIGINT` 和 `SIGTERM`。收到信号后先停止 HTTP，再按 `defer` 的反序收尾：先停 job，再关 Redis、Postgres、Mongo。

```mermaid
flowchart TD
  main["cmd/server"] --> cfg["config.InitConfig"]
  cfg --> log["logger.InitLogger"]
  log --> mongo["mongo.Init"]
  mongo --> pg["postgres.Init"]
  pg --> redis["redis.Init"]
  redis --> jobs["job.Start"]
  jobs --> router["router.InitRouter"]
  router --> srv["http.Server.ListenAndServe"]
  srv --> sig["SIGINT / SIGTERM"]
  sig --> stop["job.Stop，然后关闭 Redis、Postgres、Mongo"]
```

```go
func main() {
	config.InitConfig("")
	logger.InitLogger()

	if err := mongo.Init(); err != nil {
		logger.Log.Fatal("failed to init MongoDB", zap.Error(err))
	}
	defer mongo.Close()

	if err := postgres.Init(); err != nil {
		logger.Log.Fatal("failed to init Postgres", zap.Error(err))
	}
	defer postgres.Close()

	if err := redis.Init(); err != nil {
		logger.Log.Fatal("failed to init Redis", zap.Error(err))
	}
	defer redis.Close()

	jobCtx, stopJobs := context.WithCancel(context.Background())
	defer stopJobs()
	job.Start(jobCtx)

	r := router.InitRouter()

	srv := &http.Server{
		Addr:    fmt.Sprintf(":%d", config.C.Server.Port),
		Handler: r,
	}
	go func() {
		if err := srv.ListenAndServe(); err != nil && err != http.ErrServerClosed {
			logger.Log.Fatal("server failed", zap.Error(err))
		}
	}()

	quit := make(chan os.Signal, 1)
	signal.Notify(quit, syscall.SIGINT, syscall.SIGTERM)
	<-quit

	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	_ = srv.Shutdown(ctx)
}
```

## 请求流程

`httpserver.New` 使用 `gin.New()`。全局中间件顺序为 `Recover`、`Logger`、`CORS`。`/healthz` 和 `/readyz` 放在业务分组外面。业务路由挂在 `/api/v1`。某一组路由需要的额外中间件，挂在该 `Group` 上。

```mermaid
sequenceDiagram
  participant C as Client
  participant M as Middleware
  participant H as Handler
  participant S as Service
  participant P as Postgres
  participant G as Mongo
  participant R as Redis

  C->>M: /api/v1/...
  M->>M: Recover, Logger, CORS
  M->>H: 进入 handler
  H->>H: ShouldBind
  H->>S: ctx + req
  S->>R: model/redis
  S->>P: model/postgres
  S->>G: model/mongo
  S-->>H: data 或 error
  H-->>C: HTTP 状态码 + code/msg/data
```

集合使用 `GET` / `POST`，单资源使用 `GET` / `PATCH` / `DELETE`。创建返回 `201`，参数错误 `400`，不存在 `404`，未处理错误 `500`。响应体统一为：

```json
{"code": 0, "msg": "success", "data": {}}
```

`code` 为 `0` 表示成功。业务码和响应函数放在 `internal/httpserver`。

## 存储

| 存储 | 包 | 职责 |
| --- | --- | --- |
| Postgres | `internal/model/postgres` | 关系数据。事务、唯一约束、需要迁移的表 |
| Mongo | `internal/model/mongo` | 文档数据。结构随记录变化的集合 |
| Redis | `internal/model/redis` | 可重建的缓存、锁和短期状态 |

外部 I/O 只在 service 或更底层实现，并带 `context` 超时。写操作带幂等键。耗时任务放到 `internal/job`，接口先返回任务资源，状态可以再查。加表或加集合之前，先写索引、唯一约束和迁移/回滚。密钥与 `configs/config.yaml` 不进仓库。

## 配置

配置代码在 `internal/config`。Viper 读取 `./configs/config.yaml`，也可以用 `-config` 指定路径。进程内使用包级变量 `config.C`。仓库只提交 `configs/config.example.yaml`。

```yaml
server:
  port: 8080
log:
  level: info
mongodb:
  host: 127.0.0.1
  port: 27017
  username: ""
  password: ""
  database: app
  auth_source: admin
postgres:
  host: 127.0.0.1
  port: 5432
  username: ""
  password: ""
  database: app
  sslmode: disable
redis:
  host: 127.0.0.1
  port: 6379
  username: ""
  password: ""
  db: 0
```

```go
type Config struct {
	Server struct {
		Port int `mapstructure:"port"`
	} `mapstructure:"server"`
	Log struct {
		Level string `mapstructure:"level"`
	} `mapstructure:"log"`
	MongoDB  MongoDBConfig  `mapstructure:"mongodb"`
	Postgres PostgresConfig `mapstructure:"postgres"`
	Redis    RedisConfig    `mapstructure:"redis"`
}

var C Config

func InitConfig(path string) {
	if path != "" {
		viper.SetConfigFile(path)
	} else {
		viper.SetConfigName("config")
		viper.SetConfigType("yaml")
		viper.AddConfigPath("./configs")
		viper.AddConfigPath(".")
	}
	if err := viper.ReadInConfig(); err != nil {
		log.Fatalf("read config: %v", err)
	}
	if err := viper.Unmarshal(&C); err != nil {
		log.Fatalf("unmarshal config: %v", err)
	}
}
```

## 存储包

三个包的形状一致：包级客户端、`Init` 里带超时 `Ping`、`Close`、导出句柄。

```go
// internal/model/mongo
func Init() error // 10s Connect + Ping，失败返回 error
func Close() error
func DB() *mongo.Database

// internal/model/postgres
func Init() error // 10s Ping，使用 pgxpool
func Close()
func Pool() *pgxpool.Pool

// internal/model/redis
func Init() error // 5s Ping
func Close() error
func Client() *redis.Client
```

连接串：

- Mongo：有用户名时 `mongodb://user:pass@host:port/db?authSource=admin`，否则 `mongodb://host:port`。
- Postgres：`postgres://user:pass@host:port/db?sslmode=disable`。
- Redis：`host:port`。配置里有用户名时再设置 `Username`。

Mongo 索引在连接成功后执行 `Ensure...`。Postgres 变更先写 `migrations/` 的 up/down，再由启动或独立命令执行。

`/healthz` 表示进程还在。`/readyz` 对三个库各做一次短超时 `Ping`，任一失败返回 `500`。

## 路由、handler、service

```go
func New() *gin.Engine {
	r := gin.New()
	r.Use(Recover(), Logger(), CORS())
	r.GET("/healthz", func(c *gin.Context) {
		Success(c, http.StatusOK, gin.H{"status": "ok"})
	})
	r.GET("/readyz", ready)
	return r
}
```

```go
func InitRouter() *gin.Engine {
	r := httpserver.New()
	h := handler.NewItemHandler(service.NewItemService())
	v1 := r.Group("/api/v1")
	{
		v1.POST("/items", h.Create)
		v1.GET("/items/:itemId", h.Get)
	}
	return r
}
```

```go
type ItemHandler struct {
	service *service.ItemService
}

func NewItemHandler(service *service.ItemService) *ItemHandler {
	return &ItemHandler{service: service}
}

func (h *ItemHandler) Create(c *gin.Context) {
	var input req.CreateItemRequest
	if err := c.ShouldBindJSON(&input); err != nil {
		httpserver.BadRequest(c, "name is required")
		return
	}
	data, err := h.service.Create(c.Request.Context(), input)
	if err != nil {
		httpserver.InternalError(c)
		return
	}
	httpserver.Success(c, http.StatusCreated, data)
}
```

```go
func (s *ItemService) Create(ctx context.Context, input req.CreateItemRequest) (*res.Item, error) {
	ctx, cancel := context.WithTimeout(ctx, 3*time.Second)
	defer cancel()
	// postgres.Pool() 做事务
	// mongo.DB() 写文档
	// redis.Client() 做缓存或锁
	return nil, nil
}
```

```go
type Response struct {
	Code int    `json:"code"`
	Msg  string `json:"msg"`
	Data any    `json:"data,omitempty"`
}

func Success(c *gin.Context, status int, data any) {
	c.JSON(status, Response{Code: OK, Msg: Message(OK), Data: data})
}
```

handler 把 service 返回的错误映射成 HTTP 状态和业务码。未知错误记日志后返回 `500`，响应里只放通用错误信息。

多个资源时，在 `internal/router` 里继续挂路由。每个资源一组文件，例如 `internal/handler/item.go`、`internal/service/item.go`。同一个资源的接口变多时，在这两个目录里按动作拆文件，包名保持 `handler` 和 `service`。

## 依赖与校验

- Go `1.24`
- `github.com/gin-gonic/gin` v1.10
- `github.com/gin-contrib/cors`
- `github.com/spf13/viper`
- `go.uber.org/zap`
- `go.mongodb.org/mongo-driver`
- `github.com/jackc/pgx/v5`
- `github.com/redis/go-redis/v9`

改完 Go 代码后执行 `gofmt`、`go test ./...`、`go build ./...`。新增或变更路由时，至少覆盖一条正常路径，以及一条参数错误或不存在资源的路径。

## 生成时替换的部分

扩展具体服务时，按需调整模块路径、服务名、`configs/config.example.yaml` 里的库名，以及 `/api/v1` 下的资源名。表和集合分别进入 Postgres 或 Mongo 的决定，写在该资源的迁移和索引里。仅对实际启用且启动必需的依赖执行阻断式检查。
