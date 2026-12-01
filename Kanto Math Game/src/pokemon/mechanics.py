# [REF-0004: Type Chart System]
class TypeAdvantage:
    # (Batch 15, Kalos 12-01: X's Inverse Battles - every matchup turned over: super effective becomes not very, and not
    #  very or no effect becomes super effective. Set while an "inverse" battle is on screen: game.change_state.)
    inverse = False

    def __init__(self, chart=None):
        self.type_chart = chart if chart else {}

    def get_multiplier(self, attacker_type, defender_types):
        if not attacker_type or not defender_types:
            return 1.0

        multiplier = 1.0
        for defender_type in defender_types:
            m = self.type_chart.get(attacker_type, {}).get(defender_type, 1.0)
            if TypeAdvantage.inverse and m != 1.0:
                m = 0.5 if m > 1.0 else 2.0
            multiplier *= m
        return multiplier
