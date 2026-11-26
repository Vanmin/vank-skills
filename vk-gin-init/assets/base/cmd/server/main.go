package main

import (
	"log"

	"example.com/gin-service/internal/config"
	"example.com/gin-service/internal/handler"
	"example.com/gin-service/internal/httpserver"
)

func main() {
	engine := httpserver.New()
	handler.Register(engine)
	if err := engine.Run(config.DefaultAddr); err != nil {
		log.Fatal(err)
	}
}
