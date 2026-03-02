from abc import ABC, abstractmethod
from typing import Iterator, List, Any, Dict, TypeVar, Generic
from pydantic import BaseModel

T = TypeVar('T', bound=BaseModel)

class DataSource(ABC, Generic[T]):
    """
    Base class for all data sources.
    T: The Pydantic model type this source produces (e.g., Airline, Airport).
    """
    name: str
    entity: str
    url: str

    @abstractmethod
    def extract(self) -> Iterator[List[Dict[str, Any]]]:
        pass

    @abstractmethod
    def transform(self, raw_data: List[Dict[str, Any]]) -> List[T]:
        pass

    @abstractmethod
    def load(self, items: List[T]) -> None:
        pass