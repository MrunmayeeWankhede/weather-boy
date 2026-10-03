# Phone, service and keychain connection

The iPhone supplies an explicit location snapshot to the service. The service finds candidate 71B stops and the phone confirms the stop and walking time. The ESP32 then fetches the selected trip from the service. A hotspot gives internet access; it does not share GPS automatically.

## Local Mac demo

Run `python3 -m server.app --mode demo`, open `http://127.0.0.1:8765`, and start a sample trip. The Mac browser pairs automatically over loopback. For pairing another browser, use the **owner_token** in `.busbuddy/credentials.json`; use **device_token** only in the firmware. Do not share either token or commit `buddy_config.h`.

## Phone access

An iPhone cannot reach your Mac using `127.0.0.1`—that address means the phone itself. And Safari normally requires a secure HTTPS origin for geolocation.

For actual phone use, arrange one trusted HTTPS URL for this service, with a certificate accepted by iOS. This can be a private HTTPS reverse proxy/tunnel to the Mac, or a later hosted deployment. A tunnel sends location requests through its provider; choose one deliberately. **No tunnel, domain or hosting account is created by this project.**

Start the service with its exact externally visible origin:

```sh
python3 -m server.app --mode demo --public-origin https://YOUR-COMPANION-HOST
```

Replace the placeholder with the actual URL. Proxy that origin to `127.0.0.1:8765`, preserve the public Host header, and require HTTPS. Remote browsers enter the owner token once; the server then issues a one-day HttpOnly cookie. Keep the upstream service private. The built-in Python server is for this single-owner prototype, not hardened public hosting.

The live companion’s **Use my location** button calls `getCurrentPosition` once; permission denial offers manual stop selection. It never calls `watchPosition`. New stop selections require re-confirming the walk. Listed distances are straight-line, not walk routes. Sample mode never requests real coordinates.

## ESP32 access

Set `SERVICE_URL` to a URL the ESP32 can reach. For HTTPS, configure the correct PEM root CA in `SERVICE_ROOT_CA`; firmware waits for network time before validating TLS. It never disables certificate checking.

For a trusted same-LAN bench test only, you can explicitly allow HTTP:

```sh
python3 -m server.app --mode demo --host 0.0.0.0
```

Use the Mac’s actual LAN IPv4 address in the firmware URL and set `ALLOW_LOCAL_HTTP` to `true`. This exposes the service on the LAN and sends the device bearer token without encryption; keep it on a trusted test network. The phone’s location feature still needs HTTPS. The device token is restricted to reading state and changing direction.

When using an iPhone hotspot, enable 2.4 GHz compatibility if needed by your identified ESP32 and test both reconnection and the service’s reachability. Client-to-client routing is network-dependent. The Mac service must remain running and reachable; closing the service or leaving its network makes the keychain offline. A later hosted service removes that Mac dependency.

## Pairing reset

Stop the service and move `.busbuddy/credentials.json` somewhere private to invalidate the old credentials. Restart to generate new tokens, then update the phone pairing and firmware configuration. Sessions are memory-only and restart clears them. Keep the retired file out of Git.
