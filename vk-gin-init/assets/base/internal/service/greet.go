package service

import "example.com/gin-service/internal/model/params/res"

func Greet() res.GreetResponse {
	return res.GreetResponse{Message: "Hello, Gin!"}
}
