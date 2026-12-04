# Zadanie 9

## 1. Metryki usługi log

Wynik `docker compose exec prometheus wget -qO- http://log:5001/metrics` (linie log_attempts_total):

log_attempts_total{found="true"} 3.0
log_attempts_total{found="false"} 8.0


Wartości z panelu w Grafanie (Table view):

- found="true": 3
- found="false": 8

Dlaczego etykietą jest tylko found, a nie hash_prefix, i co się dzieje z licznikiem po `docker compose up -d --build log`:

Prywatnosc: Prometheus trzyma wartosci etykiet przez caly okres retencji (domyslnie 15 dni) i pokazuje je kazdemu, kto wejdzie do Prometheusa (bez logowania) albo Grafany. Etykieta hash_prefix zrobilaby z metryk dziennik, jakie skroty i kiedy sprawdzano  czyli dokladnie to, czego ulga log ma nie ujawniac.
Liczba szeregow: kazda nowa wartosc etykiety to osobny szereg czasowy. found ma 2 wartości, a hash_prefix 16^5 = 1 048 576, czyli nawet milion szeregów zajmujących pamięć i indeks Prometheusa.
• Reset: licznik jest tylko w pamięci procesu. Nowy kontener to nowy proces, więc liczenie zaczyna się od 0. Stare próbki zostają w Prometheusie, a rate() i increase() rozpoznają spadek jako reset licznika. Kontener powstaje od nowa tylko wtedy, gdy obraz się zmienił.

## 2. Usługa log w pipeline

Zielone uruchomienie workflow z jobem build-log: 

https://github.com/dawidkro/breach-checker/actions/runs/47325140612

Dlaczego test dymny sprawdza log usługi log:

send_to_log połyka każdy błąd (timeout + except), więc backend odpowiada "found":true także wtedy, gdy usługa log z rejestru ma zepsuty endpoint /log albo backend ma zły LOG_URL. Dotychczasowy test dymny przeszedłby mimo to; dopiero wpis w logu usługi log dowodzi, że ścieżka frontend → backend → log działa na obrazach z rejestru i że do log trafia tylko 5-znakowy prefiks.
## 3. Cache - szybko, ale nieaktualnie

Wyniki poleceń, po kolei:

~~~text
# curl przed INSERT
WKLEJ
# INSERT
WKLEJ
# curl po INSERT
WKLEJ
# TTL
WKLEJ
# DEL
WKLEJ
# curl po DEL
WKLEJ
# curl przy zatrzymanym Redisie
WKLEJ
~~~

Linie `check: hash=...` z logów backendu:

~~~text
WKLEJ
~~~

Dlaczego backend odpowiadał false, jak to naprawić i co by się stało bez `except redis.RedisError`:

WPISZ 3-4 ZDANIA