#!/bin/bash

echo "Run from django root"
python -m grpc_tools.protoc -I=./apps/grpc_service/proto --python_out=./apps/grpc_service/proto --grpc_python_out=./apps/grpc_service/proto ./apps/grpc_service/proto/ai_service.proto

echo ""
echo ""
echo "IMPORTANT (for now )"
echo "after running, django might not start"
echo "change the grpc pb file so that"
echo ""
echo "from . import ai_service_pb2 as ai__service__pb2"
echo ""
echo ""





