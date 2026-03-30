FROM node:20-alpine AS build
WORKDIR /app

COPY . .

RUN rm -rf node_modules dist package-lock.json
RUN npm install
RUN npm install -D vite @vitejs/plugin-react
RUN npx vite build

FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
