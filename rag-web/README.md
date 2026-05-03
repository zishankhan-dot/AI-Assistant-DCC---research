# RAG Dublin City Council Web Application

This is a MERN-based web application for querying the RAG model for Dublin City Council data.

## Setup

1. Install dependencies for backend:
   ```
   cd rag-web
   npm install
   ```

2. Install dependencies for frontend:
   ```
   cd client
   npm install
   ```

3. Start MongoDB (ensure it's running on localhost:27017).

4. Start the backend:
   ```
   cd rag-web
   npm start
   ```

5. Start the frontend:
   ```
   cd client
   npm start
   ```

The app will be available at http://localhost:3000.

## Usage

- Enter a query in the input field.
- Click Submit to get the summary and details from the RAG model.
- Queries are stored in MongoDB for history.