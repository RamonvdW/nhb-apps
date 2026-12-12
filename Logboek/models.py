# -*- coding: utf-8 -*-

#  Copyright (c) 2019-2026 Ramon van der Winkel.
#  All rights reserved.
#  Licensed under BSD-3-Clause-Clear. See LICENSE file for details.

from django.db import models
from django.utils import timezone
from Account.models import Account
import datetime


MAX_LEN_ACTIVITEIT = 500
MAX_LEN_GEBRUIKTE_FUNCTIE = 100


class LogboekRegel(models.Model):
    """ definitie van een regel in het logboek """

    # wanneer toegevoegd
    toegevoegd_op = models.DateTimeField()

    # traceerbaarheid naar een gebruiker
    actie_door_account = models.ForeignKey(Account, on_delete=models.CASCADE,
                                           blank=True,  # allow access input in form
                                           null=True)  # allow NULL relation in database

    # welk deel van het logboek?
    gebruikte_functie = models.CharField(max_length=MAX_LEN_GEBRUIKTE_FUNCTIE)

    # de logboek regel
    # let op: bevat newlines
    activiteit = models.CharField(max_length=MAX_LEN_ACTIVITEIT)

    def bepaal_door(self):
        """ bepaal door wie actie uitgevoerd is """
        if not self.actie_door_account:
            return 'Systeem of IT beheerder'
        naam = self.actie_door_account.volledige_naam()
        # voeg inlog naam toe, indien verschillend
        # voorkom: ramon (ramon)
        if naam != self.actie_door_account.username:
            naam = "%s (%s)" % (self.actie_door_account.username, naam)
        return naam

    def __str__(self):
        """ Lever een tekstuele beschrijving van een database record, voor de admin interface """
        return "%s (%s) %s" % (self.toegevoegd_op.strftime('%Y-%m-%d %H:%M utc'),
                               self.bepaal_door(),
                               self.gebruikte_functie)

    class Meta:
        """ meta data voor de admin interface """
        verbose_name = "Logboek regel"
        verbose_name_plural = "Logboek regels"

    objects = models.Manager()      # for the editor only

# end of file
