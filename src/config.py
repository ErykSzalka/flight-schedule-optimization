#plik konfiguracyjny

from models import Parameters


#INICJALIZACJA PARAMETROW GLOBALNYCH
PARAMETERS = Parameters(
    time_step=5,
    time_horizon=1440,
    time_window=60,
    turnaround_time=30,
    rho=0.1,
)