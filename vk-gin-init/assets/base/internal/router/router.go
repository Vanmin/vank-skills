package router

import (
	"example.com/gin-service/internal/handler"
	"example.com/gin-service/internal/httpserver"

	"github.com/gin-gonic/gin"
)

func InitRouter() *gin.Engine {
	r := httpserver.New()
	greetHandler := handler.NewGreetHandler()

	api := r.Group("/api/v1")
	{
		api.GET("/greet", greetHandler.Greet)
	}

	return r
}
