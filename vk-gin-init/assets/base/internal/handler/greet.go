package handler

import (
	"example.com/gin-service/internal/httpserver"
	"example.com/gin-service/internal/service"

	"github.com/gin-gonic/gin"
)

type GreetHandler struct{}

func NewGreetHandler() *GreetHandler {
	return &GreetHandler{}
}

func (h *GreetHandler) Greet(c *gin.Context) {
	httpserver.Success(c, service.Greet())
}
