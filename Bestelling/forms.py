# -*- coding: utf-8 -*-

#  Copyright (c) 2022-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django import forms


class ZoekBestellingForm(forms.Form):
    """ definitie van het formulier waarmee de een zoekterm in kan voeren
        om te zoeken naar een account. Wordt gebruikt voor Bestel Activiteit.
    """

    # een simpel tekstveld waarin de gebruiker de zoektekst in kan voeren
    zoekterm = forms.CharField(
                        label='Nummer of deel van naam',
                        widget=forms.TextInput(attrs={'autofocus': True}),
                        max_length=50,
                        required=False)     # allow absence

    webwinkel = forms.BooleanField(
                        label='Toon webwinkel',
                        required=False)     # allow absence

    spelden = forms.BooleanField(
                        label='Toon prestatiespelden',
                        required=False)     # allow absence

    wedstrijden = forms.BooleanField(
                        label='Toon wedstrijden',
                        required=False)     # allow absence

    evenementen = forms.BooleanField(
                        label='Toon evenementen',
                        required=False)     # allow absence

    opleidingen = forms.BooleanField(
                        label='Toon opleidingen',
                        required=False)     # allow absence

    gratis = forms.BooleanField(
                        label='Toon gratis producten',
                        required=False)     # allow absence

    def clean(self):
        super().clean()
        if "zoekterm" in self._errors:
            del self._errors["zoekterm"]

# end of file
