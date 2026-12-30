# -*- coding: utf-8 -*-

#  Copyright (c) 2020-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.contrib import admin
from Geo.models import Cluster
from Vereniging.models import Vereniging, ExterneScores


class VerenigingAdmin(admin.ModelAdmin):
    """ Admin configuratie voor Vereniging """

    ordering = ('ver_nr',)
    search_fields = ('naam', 'ver_nr')

    # filter mogelijkheid
    list_filter = ('is_actief', 'regio__rayon_nr', 'geen_wedstrijden', 'regio',)

    list_select_related = True

    filter_horizontal = ('clusters',)

    def __init__(self, model, admin_site):
        super().__init__(model, admin_site)
        self._ver_regio = None

    def get_object(self, request, object_id, from_field=None):          # pragma: no cover
        obj = super().get_object(request, object_id, from_field)
        if obj:
            assert isinstance(obj, Vereniging)
            self._ver_regio = obj.regio
        return obj

    def formfield_for_manytomany(self, db_field, request, **kwargs):    # pragma: no cover
        if db_field.name == 'clusters':
            regio_clusters = (Cluster
                              .objects
                              .select_related('regio')
                              .filter(regio=self._ver_regio)
                              .order_by('letter'))
            kwargs['queryset'] = regio_clusters
        return super().formfield_for_manytomany(db_field, request, **kwargs)


admin.site.register(Vereniging, VerenigingAdmin)
admin.site.register(ExterneScores)

# end of file
