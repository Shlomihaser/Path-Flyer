from abc import ABC, abstractmethod
from typing import Iterator, Type

import pandas as pd


class DataSource(ABC):
    """Base class for all data sources."""
    
    name: str
    entity: str
    url: str

    @abstractmethod
    def fetch(self) -> Iterator[pd.DataFrame]:
        pass

    @abstractmethod
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        pass

    @abstractmethod
    def get_schema(self) -> Type:
        pass

    @abstractmethod
    def get_model(self) -> Type:
        pass
