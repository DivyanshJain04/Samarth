# FarmerAssist AI - Intelligent Agricultural Data Analysis System

A sophisticated Q&A system that leverages data from data.gov.in to provide data-driven insights about India's agricultural sector and climate patterns. This system integrates real-time data from government sources to answer complex queriaces about agricultural production, climate impacts, and policy implications.

## Problem Statement

Government portals like data.gov.in contain thousands of valuable datasets, but they exist in varied formats across different ministries. This makes it challenging for:
- Policymakers needing cross-domain insights
- Researchers analyzing agricultural trends
- Stakeholders making data-driven decisions

Our solution bridges this gap by providing an intelligent interface that can:
- Access and integrate live data from data.gov.in
- Process complex natural language queries
- Provide data-backed insights with source citations

## Features

### 1. Data Integration
- Real-time data fetching from data.gov.in APIs
- Support for XML and JSON data formats
- Automatic type conversion and validation
- Metadata preservation and tracking

### 2. Query Processing
- Natural language question understanding
- Cross-dataset analysis capabilities
- Temporal and geographical context handling
- Source citation for all insights

### 3. Analysis Capabilities
- Agricultural production trends
- Climate pattern correlation
- Geographic comparisons
- Policy impact assessment

## Technical Architecture

### 1. Data Layer (`documentProcessor.py`)
```python
class DocumentProcessor:
    - XML/JSON parsing
    - Data type conversion
    - Metadata extraction
    - Cache management
```

### 2. RAG Layer (`rag_chain.py`)
```python
class RAGChain:
    - Context-aware processing
    - Source tracking
    - Confidence scoring
    - Response generation
```

### 3. API Layer (`app.py`)
```python
FastAPI application:
    - Query handling
    - Response formatting
    - Error management
```

## Sample Queries

1. Production Analysis:
   ```json
   {
     "question": "Compare rice production in Maharashtra vs Karnataka (2020-2023)",
     "context": {
       "agricultural": true,
       "states": ["Maharashtra", "Karnataka"],
       "years": ["2020-21", "2021-22", "2022-23"]
     }
   }
   ```

2. Climate Impact:
   ```json
   {
     "question": "How has rainfall affected rice production in Kerala?",
     "context": {
       "agricultural": true,
       "climate": true,
       "state": "Kerala",
       "years": ["2020-21", "2021-22", "2022-23"]
     }
   }
   ```

## Setup Instructions

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd farmer-assist-ai
   ```

2. Create virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   source venv/bin/activate # Linux/Mac
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables:
   ```env
   DATA_GOV_IN_API_KEY=your_key_here
   GOOGLE_API_KEY=your_key_here
   ```

5. Run the application:
   ```bash
   uvicorn app:app --reload
   ```

## API Documentation

### POST /query/
Process a natural language query about agricultural data.

Request:
```json
{
  "question": "string",
  "context": {
    "agricultural": boolean,
    "climate": boolean,
    "state": "string",
    "year": "string"
  }
}
```

Response:
```json
{
  "answer": "string",
  "sources": ["string"],
  "confidence": float
}
```

## Data Sources

Current integrations:
1. Rice Production Dataset:
   - Resource ID: `7b29b569-aa85-4bb6-8608-891cbc1f91ca`
   - Years: 2019-20 to 2024-25
   - Metrics: Production in Lakh Tonnes

2. Climate Data:
   - [Integration pending]
   - Will include rainfall patterns
   - Temperature variations
   - Seasonal metrics

## Docker Deployment

1. Build the image:
   ```bash
   docker build -t farmerassist-ai .
   ```

2. Run the container:
   ```bash
   docker run -p 8000:8000 \
     -e DATA_GOV_IN_API_KEY=your_key \
     -e GOOGLE_API_KEY=your_key \
     farmerassist-ai
   ```

## Future Enhancements

1. Data Sources:
   - Integration with more agricultural datasets
   - Additional climate data sources
   - Market price information

2. Features:
   - Time series forecasting
   - Crop recommendation system
   - Drought prediction
   - Market trend analysis

3. Interface:
   - Interactive visualizations
   - Batch query processing
   - Export capabilities
   - Mobile-friendly UI

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- data.gov.in for providing the agricultural datasets
- LangChain for RAG capabilities
- FastAPI for the web framework
