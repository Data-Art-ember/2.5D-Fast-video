"""Analytic gust in normalized screen coordinates. Positive x points right."""
from dataclasses import dataclass
from math import erf, exp, sqrt, pi

@dataclass(frozen=True)
class Wind:
    peak: float = 7.94
    width: float = .73
    crossing: float = 1920/1380
    center: float = 800/1920
    direction: int = 1

    def __post_init__(self):
        if self.width <= 0 or self.crossing < 0 or self.direction not in (-1,1):
            raise ValueError("Invalid wind parameters")

    def arrival(self,x):
        return self.peak + self.direction*(x-self.center)*self.crossing

    def pulse(self,t,x,lag=0):
        return exp(-.5*((t-lag-self.arrival(x))/self.width)**2)

    def shift(self,t,x,start=0,speed=0,boost=1,lag=0):
        """Signed travel since start. Use the fixed emission point x."""
        a=self.arrival(x)+lag
        area=self.width*sqrt(pi/2)*(erf((t-a)/(self.width*sqrt(2)))-erf((start-a)/(self.width*sqrt(2))))
        return self.direction*(speed*(t-start)+boost*area)
