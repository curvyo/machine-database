# Curvyo machine database

Facts about laser cutters and CNC mills, one file per machine, for any program that wants them.
Released into the public domain under [CC0 1.0](LICENSE): copy, change and ship it without asking.

- Entries: `data/machines/<id>.toml`, format in [SCHEMA.md](SCHEMA.md).
- Every value names its source: the vendor's own public manual, datasheet or product page (also a
  vendor manual re-hosted on manualslib or manuals.plus), with the page or section. Manual files are
  never stored here. A value the vendor does not state is left out.
- Never copied from the machine files that ship inside LightBurn, Fusion or other programs. A LightBurn
  profile the vendor publishes counts as a vendor source.
- LightBurn: `python3 -I scripts/lightburn.py import FILE.lbdev|.lbzip --vendor NAME --url URL` drafts entries
  from a vendor profile; `python3 -I scripts/lightburn.py export data/machines/*.toml -o curvyo.lbzip`
  writes LightBurn devices for the laser entries.
- Check before a pull request: `python3 -I scripts/check.py` and `python3 -I -m unittest discover -s tests` (Python 3.11 or later, no packages).
- Releases are tags `v1`, `v2`, ... Curvyo and the Curvyo connector embed a pinned release; nothing is
  downloaded at run time.

Entries describe what a machine is built with. They are never safety limits: the controller's own
settings and the connector's checks decide what a machine may do.
