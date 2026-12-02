from instrument.instrument_tcp import InstrumentTcp


class Thermal(InstrumentTcp):

    DEF_MODEL = "ELDROTEC"
    DEF_ADDRESS = "192.1.0.100:1234"

    AMBIENT = False
    JUNCTION = True

    def __init__(self, instrument):
        super().__init__(instrument)
        self._model = self._model or self.DEF_MODEL

    def set_themal_source(self, source):
        pass

    def set_setpoint(self, setpoint):
        pass

    def start(self, setpoint):
        pass

    def stop(self, setpoint):
        pass
