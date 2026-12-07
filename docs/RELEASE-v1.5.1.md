Fix browser requests hanging when an idle speculative connection monopolizes
the stock single-connection WSGI server. Use concurrent request handling with
bounded connection slots and a five-second socket timeout. Health, status and
prepared images remain responsive while a browser connection is idle or NYT
refresh is running. Concurrent NYT requests share the last good cache instead
of starting duplicate downloads/conversions.

Validation includes real socket regressions for six idle browser connections,
incomplete headers, a blocked NYT refresh, and the WSGI threading flag. Container
smoke coverage now exercises idle connections against the packaged server.
Edition 001, its publication date, prepared PNGs and the 05:00 Pacific boundary
are unchanged.
