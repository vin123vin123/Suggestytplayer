[app]
title = My YouTube TV
package.name = myyoutubetv
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 1.0
requirements = python3,kivy,pyjnius

# Landscape works best on TVs and still rotates on phones
orientation = landscape
fullscreen = 1

# Required permissions for streaming
android.permissions = INTERNET,ACCESS_NETWORK_STATE

# Allow running on both standard phones and Android TV (Leanback)
android.features = android.hardware.touchscreen=false,android.software.leanback=false

# Add Leanback launcher intent so it shows up on Android TV Home Screen
android.manifest.intent_filters = tv_intent.xml
