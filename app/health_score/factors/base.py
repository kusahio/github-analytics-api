from abc import ABC, abstractmethod


class HealthFactor(ABC):
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def weight(self) -> float:
        pass

    @abstractmethod
    def compute(self, context: dict) -> float:
        pass
