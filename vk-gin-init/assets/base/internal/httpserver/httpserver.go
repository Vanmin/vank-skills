package httpserver

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

type response struct {
	Code int    `json:"code"`
	Msg  string `json:"msg"`
	Data any    `json:"data"`
}

func New() *gin.Engine {
	engine := gin.New()
	engine.Use(gin.Recovery(), gin.Logger())
	return engine
}

func Success(ctx *gin.Context, data any) {
	ctx.JSON(http.StatusOK, response{Code: 0, Msg: "success", Data: data})
}
