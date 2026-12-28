---
title: colab-gpu-bridge
date: 2026-11-14
description: 把 Google Colab 的 GPU 當成區網裡的一台 Ollama 來用，其他程式照平常的方式連線。要用自己的 Google 帳號登入。
repo: https://github.com/YongRui0402/colab-gpu-bridge
flow: [區網裡的程式, colab-gpu-bridge, Colab GPU 上的 Ollama]
install: |
  git clone https://github.com/YongRui0402/colab-gpu-bridge.git
  cd colab-gpu-bridge
  cp .env.example .env
  docker compose up -d --build
---
