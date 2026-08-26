# ═══════════════════════════════════════════
# 前端 Dockerfile：React + TypeScript + Vite → Nginx
# ═══════════════════════════════════════════

# ── 构建阶段 ──
FROM node:20-alpine AS builder

WORKDIR /app

# 复制依赖文件
COPY package.json package-lock.json* ./

# 安装依赖
RUN npm install --legacy-peer-deps

# 复制源码
COPY . .

# 构建生产版本
RUN npm run build

# ── 运行阶段 ──
FROM nginx:alpine

# 复制构建产物到 Nginx
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制 Nginx 配置（支持 SPA 路由）
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 暴露端口
EXPOSE 80

# 健康检查
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD wget -qO- http://localhost/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
