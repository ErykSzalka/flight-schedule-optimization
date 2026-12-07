#klasy i struktury danych

from dataclasses import dataclass, field



#ZBIORY I PARAMETRY MODELU MATEMATYCZNEGO
@dataclass(frozen=True, slots=True)
class Aircraft:
    id: int     #identyfikator samolotu
    capacity: int  #maksymalna liczba pasażerów
    aircraft_class: int    #klasa zasięgu samolotu (1, 2, 3)
    operating_cost: float    #koszt eksploatacji
    initial_airport: str  #lotnisko początkowe


@dataclass(frozen=True, slots=True)
class Flight:

    id: int       #identyfikator lotu
    departure_airport: str   #lotnisko wylotu
    arrival_airport: str    #lotnisko docelowe
    duration: int    #czas trwania lotu
    required_class: int   #wymagana klasa zasięgu
    planned_departure: int   #planowany czas odlotu
    base_demand: int    #bazowy popyt na lot
    base_price: float  #bazowa cena biletu


@dataclass(frozen=True, slots=True)
class Airport:
    id: str   #identyfikator lotniska
    capacity: int  #maksymalna liczba operacji


@dataclass(frozen=True, slots=True)
class TimeSlot:
    time: int     #czas
    slot_cost: float     #opłata za slot
    price_multiplier: float  #współczynnik ceny biletu
    demand_multiplier: float #współczynnik popytu

@dataclass(frozen=True, slots=True)
class PriceLevel:
    id: int         #numer progu cenowego
    price_multiplier: float  #mnożnik ceny biletu
    demand_fraction: float   #udział popytu

#PARAMETRY GLOBALNE
@dataclass(frozen=True, slots=True)
class Parameters:
    time_step: int    #krok czasu
    time_horizon: int   #horyzont planowania
    time_window: int    #dopuszczalne odchylenie
    turnaround_time: int   #czas obsługi naziemne
    rho:float #wsp przenoszenia kosztow

#INSTANCJA PROBLEMU
@dataclass(frozen=True, slots=True)
class ProblemInstance:

    aircrafts: dict[int, Aircraft]  #I
    flights: dict[int, Flight]  #J
    airports: dict[str, Airport]   #K
    time_slots: dict[int, TimeSlot]  #T
    price_levels: dict[int, PriceLevel] #M
    parameters: Parameters

#ZMIENNE DECYZYJNE
@dataclass(slots=True)
class ScheduledFlight:
    flight_id: int
    aircraft_id: int
    departure_time: int
    passengers: dict[int, int] = field(default_factory=dict)
    @property
    def total_passengers(self) -> int:
        return sum(self.passengers.values())


@dataclass(slots=True)
class Schedule:
    flights: list[ScheduledFlight] = field(default_factory=list)