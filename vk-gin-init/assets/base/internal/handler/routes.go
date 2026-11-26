package handler

import (
	"example.com/gin-service/internal/httpserver"
	"example.com/gin-service/internal/service"
	"github.com/gin-gonic/gin"
)

func Register(engine *gin.Engine) {
	api := engine.Group("/api/v1")
	api.GET("/greet", greet)
}

func greet(ctx *gin.Context) {
	httpserver.Success(ctx, service.Greet())
}
