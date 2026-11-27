package main

import (
	"log"

	"example.com/gin-service/internal/config"
	"example.com/gin-service/internal/router"
)

func main() {
	engine := router.InitRouter()
	if err := engine.Run(config.DefaultAddr); err != nil {
		log.Fatal(err)
	}
}
