# Original Fitbit Aria firmware feasibility

Reviewed 28 November 2026. Evidence comes from local inspection of the stock version 35, 38, and 39 download files, the existing Helvetic protocol notes, and published hardware documentation. No candidate firmware ran on a scale.

## Download coverage

Tested the original Fitbit firmware endpoint over HTTP and HTTPS for versions 1–50 using the all-zero placeholder serial. Versions 35, 38, and 39 returned firmware. Every other number returned HTTP 404. Versions 33 and 37 also returned 404 with both other documented placeholder serials. The Wayback Machine index listed one archived firmware response for version 35. The verified downloads are stored locally under the Git-ignored `firmware/` directory. [Historical download list](../../firmware.md#firmware-updates) · [Fitbit version 39 release notes](https://support.google.com/googlehealth/answer/14236725)

## Server address

All three stock downloads match the SHA-256 values in [firmware.md](../../firmware.md). Each contains a single standalone, NUL-terminated `www.fitbit.com` string near paths for registration, validation, measurement upload, and firmware download. The [Aria protocol notes](../../protocol.md#step-4-activation) also show `www.fitbit.com` as the host in an actual registration request.

| Firmware | Image size in bytes | Standalone hostname file offset |
| --- | ---: | ---: |
| 35 | 459,702 | `0x3d071` |
| 38 | 460,182 | `0x3d1c9` |
| 39 | 460,710 | `0x3d3f1` |

An in-memory test substituted the 14-byte `aria.home.arpa` for this 14-byte string in each image. The test verified that the length, NUL terminator, and every byte outside the hostname stayed identical. This establishes that the text fits in place. Whether the running scale uses that field for every request and accepts a modified package is open. `aria.home.arpa` is a candidate for an ordinary local DNS record. [RFC 8375](https://www.rfc-editor.org/rfc/rfc8375.html)

Each file contains three more instances of `www.fitbit.com` within longer strings. Two are DNS error messages. One belongs to embedded JavaScript that constructs the setup address using `.scale.www.fitbit.com`. Helvetic already documents provisioning directly against the scale’s setup address, so that browser flow can be handled separately. No literal `aria.fitbit.com` was found in case-insensitive ASCII or UTF-16 searches. That leaves open constructed names and differences on other firmware versions. The inspected setup form and published UART console command list revealed no server override. [Setup protocol](../../protocol.md#step-3-send-the-wifi-settings) · [Aria UART observations](https://github.com/Suisse00/fitbit_aria_serial_cmd)

## Image format and integrity

The original files contain readable ARM instructions, hostname strings, HTML, JavaScript, and PNGs. Each begins with four NUL-terminated ASCII fields consistent with the updater's diagnostic for format version, firmware version, internal image bitmap, and external image count. Using the bitmap `7` and external count `1`, the length-prefixed data accounts for every byte in each file. No separate signature trailer is evident. This establishes that the package as a whole is in plaintext. It does not establish that every section is unencrypted or that all integrity checks have been identified.

| Firmware | Internal image starts | External filesystem start | Stored filesystem CRC-16 |
| --- | --- | --- | --- |
| 35 | `0x10`, `0x1f899`, `0x3e814` | `0x5d926` | `0x0b62` |
| 38 | `0x10`, `0x1f9f1`, `0x3e96c` | `0x5da7e` | `0xd71e` |
| 39 | `0x10`, `0x1fc01`, `0x3eb7c` | `0x5dc8e` | `0xd71e` |

The third internal image is identical in the three versions and starts with ARM branch instructions, consistent with the GainSpan WLAN firmware. The external image declares flash address `0x60000` and contains a filesystem with 15 entries. All three filesystem trailers match a CRC-16/XMODEM over the filesystem bytes from the `0xc0de` magic up to the size declared in the filesystem header. The second word of the filesystem header remains unidentified. Embedded PNG chunk CRC-32s also match. The network hostname sits in the second internal image, outside the confirmed filesystem checksum.

The SHA-256 values in [firmware.md](../../firmware.md#checksums) identify the downloaded files. The CRC-16 in the [upload protocol](../../protocol.md#measurement-uploads) belongs to the measurement messages. Each check has a different scope. Whether Aria applies additional integrity or authenticity checks to the internal images remains open.

## Installing a change

The stock Aria periodically asks the server about updates. The documented response can contain a firmware URL, which the scale fetches itself. Helvetic currently reports that no update is available. First installation tests would use a genuine image to verify the exact stock response, download and version rules on a spare scale. Separately, GainSpan documents a factory programming interface on the GS1011M over UART0 or slave SPI, including checksums for its host interface. The observed Aria diagnostic console is UART1, a different interface. Access to the programming pins on the Aria PCB, compatibility of the downloaded package with the factory tool, and a complete backup and restore have not been demonstrated. [Update response](../../protocol.md#server---aria-comms-aria_upload_response_envelope3) · [Helvetic upload handler](../../helvetic/views/aria_api.py#L174) · [GainSpan module datasheet](https://s3.amazonaws.com/site_support/uploads/document_upload/GS1011M_Datasheet_rev_1_6.pdf) · [GainSpan programming guide](https://s3.amazonaws.com/site_support/uploads/document_upload/Programing_GainSpan_Module_-_Protocol_Info_v1_3.pdf) · [Aria teardown](https://pooloferrors.com/project/2015/01/10/fitbit-teardown.html)

If the firmware work resumes, confirm the active host for registration, profile refresh, and upload on the hardware revision being tested. Use a spare scale to verify that a stock backup can be restored before testing an alternative hostname. The acceptance test is to pair, retrieve a named profile, and upload a weigh-in to Helvetic using only the local hostname after a power cycle.

## Feature boundaries

- **Helvetic can already influence on-scale behavior.** The existing reply supplies the clock, units, profile names, and weight bounds for choosing a profile. Changes to matching bounds can be tried on the server. An observed version 39 terminal log shows the scale comparing a measurement to the supplied bounds before selecting Guest. Exports, health platform sync, notifications, and guest reassignment also belong on the server. [Helvetic upload handler](../../helvetic/views/aria_api.py#L140) · [Version 39 measurement log](https://gist.github.com/jeromyevans/32260f20dcd4a956a5c65f512911a468)
- **The application firmware is a candidate for changing prompts or interaction.** Version 39 contains the strings `LINKING TO FITBIT` and `NO SYNC`, and the observed diagnostic console can display text on the existing LCD. Changing the profile picker or retry behavior would require tracing and testing the application logic. [Aria UART observations](https://github.com/Suisse00/fitbit_aria_serial_cmd)
- **Radio and sensor changes have separate constraints.** The GainSpan module is a 2.4 GHz 802.11b part. A version 39 Aria reports separate firmware for its measurement controller, so changes to sensing or calibration need independent hardware investigation. [GainSpan module datasheet](https://s3.amazonaws.com/site_support/uploads/document_upload/GS1011M_Datasheet_rev_1_6.pdf) · [Aria teardown and diagnostic output](https://pooloferrors.com/project/2015/01/10/fitbit-teardown.html)
