#!/bin/bash

mprof run python manage.py runserver
mprof plot --output memory_profile.png
