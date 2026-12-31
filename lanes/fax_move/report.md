# The address that moved twice

An email address for an office fax machine sounds location independent. In the TPC experiment, the destination number itself was written into the address, backwards, digit by digit. A 1994 office move lets us watch the two versions circulate at the same time.

## The documentary test

**F1 · probable.** The Electronic Frontier Foundation advertised a TPC Internet fax gateway as an organizational contact. In [EFFector Online, December 15, 1994, lines 23–40](https://github.com/arkdevil/softpanorama/blob/8be4017bbaee5c9cdc6a95cb6ca5c70f2dd67b06/sp70/reprint/effector.c70#L23-L40), EFF announces a move and says email and network server addresses will remain the same. [Lines 356–372](https://github.com/arkdevil/softpanorama/blob/8be4017bbaee5c9cdc6a95cb6ca5c70f2dd67b06/sp70/reprint/effector.c70#L356-L372) give two groups of phone numbers, the second marked for after December 17. A single Internet fax gate appears below both. This is evidence of a published contact route. No successful transmission or sponsor payment is inferred. “Email” could easily refer to ordinary staff addresses alone.

**F2 · verified string comparison on these copies.** Apply [RFC 1528 lines 73–98](https://github.com/mcpherrinm/rfc-mirror/blob/07f42f950695f20896e6505838c2663e54a0140c/rfc1528.txt#L73-L98) in reverse. The eleven labels in the December gateway reconstruct the earlier fax number exactly, excluding the later one. In an [EFF open letter dated January 23, 1995](https://github.com/arkdevil/softpanorama/blob/8be4017bbaee5c9cdc6a95cb6ca5c70f2dd67b06/sp71/mirror/announce/cos.a71#L85-L93), the identical mailbox name now has a different suffix, which decodes to the new fax number. Forward order fails for both. The publication date, protocol and transcription each answer different questions.

**F3 · verified within the selected files.** Two guides posted March 22, 95 calendar days after the December 17 boundary, still paired the old fax with the old Internet address. The apparent conflict dissolves when the revision dates are checked.

| Guide | Posting header | Internal update | Gateway |
| --- | --- | --- | --- |
| Online Outposts | [March 22](https://github.com/CarlKCarlK/CAF/blob/18b78144b04456ce686e51a0439621a79a6988f8/batch/mar_26_1995#L3448-L3449) | [October 25, 1994](https://github.com/CarlKCarlK/CAF/blob/18b78144b04456ce686e51a0439621a79a6988f8/batch/mar_26_1995#L3472) | [4694–4697](https://github.com/CarlKCarlK/CAF/blob/18b78144b04456ce686e51a0439621a79a6988f8/batch/mar_26_1995#L4694-L4697) |
| Online Activism Resource List | [March 22](https://github.com/CarlKCarlK/CAF/blob/18b78144b04456ce686e51a0439621a79a6988f8/batch/mar_26_1995#L4804-L4805) | [October 14, 1994](https://github.com/CarlKCarlK/CAF/blob/18b78144b04456ce686e51a0439621a79a6988f8/batch/mar_26_1995#L4828) | [6131–6134](https://github.com/CarlKCarlK/CAF/blob/18b78144b04456ce686e51a0439621a79a6988f8/batch/mar_26_1995#L6131-L6134) |

**F4 · unresolved.** Number forwarding, local reassignment, gateway configuration and actual usage remain unknown. A stale directory entry does not establish lost messages. The next test is an archival service notice documenting an overlap or a retirement date. Do not contact these addresses. This small example shows why an updated publication timestamp cannot by itself date the practice it describes.

## Provenance and exclusions

Exploratory, 2026-12-31 UTC. Followed the [cooperative's sponsorship rules](../public_services/report.md) with GitHub code searches. “tpc.int” + “paid advertisement” −RFC found a copy. “tpc.int” + “sponsor” + fax was dominated in the first 12 by copies. “tpc.int” + “arbitration” + “minutes” failed with HTTP 503. “tpc.int” + “sponsored by” + fax found EFFector. Its actual sponsorship references at 237 and 273 concern a separate event. The useful lead was the footer.

The query `"remote-printer.EFF" "tpc.int"` returned 46 file hits. Examined all eight listed CAF batch files and two dated EFF notices from the Softpanorama reprint collection. This sample was selected on the address prefix. Do not estimate frequency or last occurrence. Twelve matched CAF passages, eight posted after December 17, derive from two repeating guides. Treat EFF contacts and reprints as one institutional chain. The [manifest](sources.json) pins copies, [notices](notices.csv) retain LF line numbers, and [check.py](check.py) tests both numbers, revision dates and counts without exporting contacts. The separate standards records specify the mapping. They do not corroborate EFF operations.

Additional GITenberg survey `org:GITenberg internet in:name`, case-insensitive line expression `tpc\.int|Internet.*fax|fax.*(service|Internet)|remote.print|fax gateway`. Seven text sources in [manifest](../../results/internet.json), plus item 40 available as [PDF](https://github.com/GITenberg/NorthWestNet-User-Services-Internet-Resource-Guide--NUSIRG-_40/blob/44381558ae79279be24737a9450c06ba470666ad/40-pdf.pdf) only in the formats used here, screened with pdftotext. 118 lines 8066–70 describe a fee-based AnyWare gateway. No automatic TPC identification.
