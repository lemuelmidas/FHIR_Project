#FROM node:18-alpine
#WORKDIR /app
#COPY package.json .
#RUN npm install
#COPY . .
#EXPOSE 3000
#CMD ["npm", "run", "dev"]


# Base image
FROM node:20-alpine

# Set working directory
WORKDIR /app

# Copy files
COPY package*.json ./
RUN npm install

COPY . .

# Expose frontend port
EXPOSE 3000

# Build the Next.js app
RUN npm run build

# Start app
CMD ["npm", "start"]
