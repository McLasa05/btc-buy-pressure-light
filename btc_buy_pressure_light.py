# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }
import genlayer as gl
from genlayer.types import *
import json


# BTC Buy Pressure Light / Semaforo de presion compradora de BTC
# Reads the last CLOSED hourly BTC/USDT candle on Binance and computes which
# share of the volume was aggressive buying (taker buy volume).
# Lee la ultima vela horaria YA CERRADA de BTC/USDT en Binance y calcula que
# parte del volumen fue compra agresiva.
#   - percentage >= green_level -> "green"  (strong buying / mucha compra)
#   - percentage <= red_level   -> "red"    (strong selling / mucha venta)
#   - in between                -> "amber"  (balanced / equilibrio)
class BtcBuyPressureLight(gl.contract.Contract):
    # --- Storage / Memoria ---
    owner: Address       # who deployed the contract / quien lo publico
    green_level: u256    # green from this % / verde desde este %
    red_level: u256      # red up to this % / rojo hasta este %
    percentage: u256     # last buy % computed / ultimo % de compra
    color: str           # last color / ultimo color

    # --- Constructor / Nacimiento: runs once on deploy ---
    def __init__(self, green_level: int, red_level: int):
        if green_level > 100:
            raise gl.vm.UserError("green_level cannot exceed 100")
        if red_level >= green_level:
            raise gl.vm.UserError("red_level must be lower than green_level")
        self.owner = gl.message.sender_address
        self.green_level = u256(green_level)
        self.red_level = u256(red_level)
        self.percentage = u256(0)
        self.color = "no data"

    # --- Change levels, owner only / Cambiar niveles, solo el dueno ---
    @gl.public.write
    def set_levels(self, green_level: int, red_level: int):
        if gl.message.sender_address != self.owner:
            raise gl.vm.UserError("Only the owner can change the levels")
        if green_level > 100:
            raise gl.vm.UserError("green_level cannot exceed 100")
        if red_level >= green_level:
            raise gl.vm.UserError("red_level must be lower than green_level")
        self.green_level = u256(green_level)
        self.red_level = u256(red_level)

    # --- Fetch data and recompute / Consultar internet y recalcular ---
    @gl.public.write
    def update(self):
        # Non-deterministic block: each validator runs it on its own.
        # It uses the last CLOSED hour, whose data no longer changes, so all
        # validators get the same percentage.
        # Bloque no determinista: cada validador lo ejecuta por su cuenta.
        # Usa la hora ya cerrada, cuyos datos no cambian.
        def fetch_percentage() -> int:
            url = "https://data-api.binance.vision/api/v3/klines?symbol=BTCUSDT&interval=1h&limit=2"
            response = gl.nondet.web.get(url)
            candles = json.loads(response.body.decode("utf-8"))
            candle = candles[0]                  # [0] = closed hour / hora cerrada
            total_volume = float(candle[5])      # index 5: total volume / volumen total
            buy_volume = float(candle[9])        # index 9: taker buy volume / compra agresiva
            if total_volume == 0:
                return 50                        # no volume: treat as balanced / sin volumen: equilibrio
            return int(buy_volume / total_volume * 100)

        # Consensus: every validator must get exactly the same percentage.
        # Acuerdo: todos deben obtener exactamente el mismo porcentaje.
        percentage = gl.eq_principle.strict_eq(fetch_percentage)

        # Normal (deterministic) code from here: store and pick the color.
        # A partir de aqui, codigo normal: guardar y decidir el color.
        self.percentage = u256(percentage)
        if percentage >= int(self.green_level):
            self.color = "green"
        elif percentage <= int(self.red_level):
            self.color = "red"
        else:
            self.color = "amber"

    # --- Read status, free / Leer el estado, gratis ---
    @gl.public.view
    def get_status(self) -> str:
        return (
            f"Color: {self.color} | "
            f"Buy: {int(self.percentage)}% | "
            f"Green from {int(self.green_level)}% | "
            f"Red up to {int(self.red_level)}%"
        )
