package service

import "example.com/gin-service/internal/params/res"

func Greet() res.GreetResponse {
	return res.GreetResponse{Message: "Hello, Gin!"}
}
