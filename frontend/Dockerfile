FROM node:18-alpine

WORKDIR /app

# Copy package configurations and install
COPY package.json .
RUN npm install

# Copy application source
COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev", "--", "--port", "3000", "--host"]
