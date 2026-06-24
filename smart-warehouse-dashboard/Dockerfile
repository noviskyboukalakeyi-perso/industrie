FROM node:20-alpine

WORKDIR /app

# Copy dependency definition
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm install

# Copy application source
COPY . .

# Expose port for Next.js
EXPOSE 3000

# Start development server
CMD ["npm", "run", "dev"]
