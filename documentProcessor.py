from langchain_community.document_loaders import TextLoader, CSVLoader
from langchain.text_splitter import CharacterTextSplitter
import pandas as pd
import requests
from typing import List, Dict, Optional, Union
import json
import xml.etree.ElementTree as ET
from datetime import datetime

class DocumentProcessor:
    def __init__(self, base_api_key: str = None):
        self.base_url = "https://api.data.gov.in/resource"
        self.api_key = base_api_key or "579b464db66ec23bdd000001cdd3946e44ce4aad7209ff7b23ac571b"
        self.cached_data = {}
        self.supported_formats = ["json", "xml"]

    def set_api_key(self, api_key: str):
        self.api_key = api_key

    def fetch_agricultural_data(self, resource_id: str, params: Dict = None) -> List[dict]:
        """Fetch agricultural data from data.gov.in"""
        if params is None:
            params = {}
        
        endpoint = f"{self.base_url}/{resource_id}"
        try:
            response = requests.get(
                endpoint,
                params={
                    **params,
                    "api-key": self.api_key,
                    "format": "xml"  # Request XML format
                }
            )
            response.raise_for_status()
            
            # Parse XML response
            root = ET.fromstring(response.content)
            
            # Extract metadata
            metadata = {
                "title": root.find("title").text,
                "description": root.find("desc").text,
                "source": root.find("source").text,
                "created_date": root.find("created_date").text,
                "updated_date": root.find("updated_date").text
            }
            
            # Extract field definitions
            fields = []
            for field in root.findall("field/item"):
                fields.append({
                    "id": field.find("id").text,
                    "name": field.find("name").text,
                    "type": field.find("type").text
                })
            
            # Extract records
            records = []
            for record in root.findall("records/item"):
                record_data = {}
                for field in fields:
                    field_id = field["id"]
                    value = record.find(field_id).text
                    # Convert types based on field definition
                    if field["type"] == "double":
                        value = float(value)
                    record_data[field["name"]] = value
                record_data["metadata"] = metadata
                records.append(record_data)
            
            return self._process_raw_data({"records": records}, "agriculture")
        except Exception as e:
            print(f"Error fetching agricultural data: {str(e)}")
            return []

    def fetch_climate_data(self, resource_id: str, params: Dict = None) -> List[dict]:
        """Fetch climate data from data.gov.in"""
        if params is None:
            params = {}
            
        endpoint = f"{self.base_url}/{resource_id}"
        try:
            response = requests.get(
                endpoint,
                params={
                    **params,
                    "api-key": self.api_key,
                    "format": "xml"
                }
            )
            response.raise_for_status()
            
            # Parse XML response
            root = ET.fromstring(response.content)
            
            # Extract metadata
            metadata = {
                "title": root.find("title").text,
                "description": root.find("desc").text,
                "source": root.find("source").text,
                "created_date": root.find("created_date").text,
                "updated_date": root.find("updated_date").text
            }
            
            # Extract field definitions and records
            fields = []
            for field in root.findall("field/item"):
                fields.append({
                    "id": field.find("id").text,
                    "name": field.find("name").text,
                    "type": field.find("type").text
                })
            
            # Extract records with proper type conversion
            records = []
            for record in root.findall("records/item"):
                record_data = {}
                for field in fields:
                    field_id = field["id"]
                    value = record.find(field_id).text
                    # Convert types based on field definition
                    if field["type"] == "double":
                        value = float(value)
                    record_data[field["name"]] = value
                record_data["metadata"] = metadata
                records.append(record_data)
            
            return self._process_raw_data({"records": records}, "climate")
        except Exception as e:
            print(f"Error fetching climate data: {str(e)}")
            return []

    def _process_raw_data(self, data: Dict, source_type: str) -> List[dict]:
        """Process raw API response into structured format"""
        if not data or "records" not in data:
            return []
        
        records = data["records"]
        for record in records:
            record["source_type"] = source_type
            record["source"] = f"data.gov.in/{source_type}"
        
        return records

    def create_documents(self, data: List[dict]) -> List:
        """Convert structured data into document format for RAG"""
        if not data:
            return []
            
        # Convert to DataFrame for easier processing
        df = pd.DataFrame(data)
        loader = CSVLoader(df.to_csv(index=False))
        documents = loader.load()
        
        # Split into chunks for better retrieval
        splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        return splitter.split_documents(documents)

    def process_query(self, query_params: Dict) -> List:
        """Process a query by fetching and combining relevant data"""
        all_data = []
        
        # Example resource IDs - these should be configured based on the actual data needed
        agricultural_resources = {
            "rice_production": "7b29b569-aa85-4bb6-8608-891cbc1f91ca"
        }
        
        # Fetch agricultural data
        if query_params.get("agricultural"):
            for data_type, resource_id in agricultural_resources.items():
                params = {
                    "year": query_params.get("year"),
                    "state": query_params.get("state")
                }
                agri_data = self.fetch_agricultural_data(resource_id, params)
                all_data.extend(agri_data)
        
        # Fetch climate data
        if query_params.get("climate"):
            climate_resources = {}  # Add climate data resource IDs
            for data_type, resource_id in climate_resources.items():
                params = {
                    "year": query_params.get("year"),
                    "state": query_params.get("state")
                }
                climate_data = self.fetch_climate_data(resource_id, params)
                all_data.extend(climate_data)
        
        return self.create_documents(all_data)

if __name__ == "__main__":
    processor = DocumentProcessor()
    processor.set_api_key("your-api-key-here")
    
    # Example query
    query_params = {
        "agricultural": True,
        "climate": True,
        "state": "Maharashtra",
        "year": 2023
    }
    
    documents = processor.process_query(query_params)
    print(f"Processed {len(documents)} documents")