#!/bin/bash

# 设置可见的 GPU 设备
export CUDA_VISIBLE_DEVICES=0,1
export NCCL_P2P_LEVEL=NVL
# 设置端口号
PORT=6433


# 使用 vllm 启动服务

# vllm serve /home/LLMs/Qwen/QwQ-32B/ \
#     --port $PORT \
#     --tensor-parallel-size 2 
# vllm serve /home/LLMs/Qwen/Qwen2.5-14B-Instruct/ \
#     --port $PORT \
#     --tensor-parallel-size 2

vllm serve /home/LLMs/Meta-Llama-3.1-8B-Instruct \
    --port $PORT \
    --tensor-parallel-size 2
    --dtype float32