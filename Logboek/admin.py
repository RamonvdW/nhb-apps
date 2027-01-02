# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2027 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.contrib import admin
from django.forms import ModelForm, Textarea
from Logboek.models import LogboekRegel


class LogboekRegelForm(ModelForm):

    class Meta:
        model = LogboekRegel
        fields = '__all__'
        widgets = {
            'activiteit': Textarea(attrs={'cols': 80, 'rows': 5}),
        }


class LogboekRegelAdmin(admin.ModelAdmin):

    readonly_fields = ('toegevoegd_op', 'actie_door_account',)

    list_filter = ('gebruikte_functie',)

    search_fields = ('activiteit', 'actie_door_account__username')

    # volgorde van de te tonen velden
    fieldsets = [
        (
            None,
            {
                'fields': (
                    'toegevoegd_op',
                    'actie_door_account',
                    'gebruikte_functie',
                    'activiteit',
                )
            },
        ),
    ]

    # dit formulier toont het Activiteit veld groter en leesbaarder
    # standaard toonde het een afgekapte one-liner
    form = LogboekRegelForm


admin.site.register(LogboekRegel, LogboekRegelAdmin)

# end of file
