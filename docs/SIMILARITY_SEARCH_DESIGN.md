# Similarity Search Design

## Overview
The similarity search system will use TF-IDF and cosine similarity to identify similar tickets based on their subject and description.

## Components
1. **TF-IDF Vectorizer**: Precomputed at startup using historical tickets.
2. **Sparse Matrix**: Stores ticket vectors for efficient similarity computation.
3. **Endpoints**:
   - `/similar-tickets`: Accepts a new ticket and returns top-3 matches.
   - `/health`: Health check endpoint.

## Data Flow
1. User submits a ticket via the frontend.
2. Backend computes similarity and returns ranked matches.
3. Frontend displays results with match reasons and resolution notes.