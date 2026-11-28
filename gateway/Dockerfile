
FROM node:22-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci --omit=dev

COPY src ./src

ENV PORT=3000
ENV TELEMETRY_SERVICE_URL=http://backend:8001

EXPOSE 3000

CMD ["npm", "start"]
