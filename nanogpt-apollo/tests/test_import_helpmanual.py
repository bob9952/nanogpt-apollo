import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.import_helpmanual import convert_helpmanual  # noqa: E402


def test_convert_helpmanual_filters_stubs_dupes_and_noise(tmp_path):
    hm = tmp_path / "hm"
    (hm / "Maps").mkdir(parents=True)
    (hm / "Topics").mkdir(parents=True)

    (hm / "Maps" / "table_of_contents.xml").write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<map>
  <topicref href="" build="FINANSIJE">
    <caption>Finansije</caption>
    <topicref href="Zbirna_Faktura" build="FINANSIJE">
      <caption>Zbirna faktura</caption>
    </topicref>
    <topicref href="Zbirna_Faktura" build="FINANSIJE">
      <caption>Zbirna faktura duplikat</caption>
    </topicref>
    <topicref href="Prazna_Tema" build="FINANSIJE">
      <caption>Prazna</caption>
    </topicref>
    <topicref href="Draft_Tema" build="PRIVREMENO_ISKLJUCI">
      <caption>Privremeno iskljuceno</caption>
    </topicref>
  </topicref>
  <topicref href="" build="">
    <caption>nerasporedjeno</caption>
    <topicref href="Avio_Staro">
      <caption>Avio</caption>
    </topicref>
  </topicref>
</map>""",
        encoding="utf-8",
    )

    (hm / "Topics" / "Zbirna_Faktura.xml").write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<topic>
  <title>Automatsko kreiranje zbirne fakture</title>
  <body>
    <header><para styleclass="Heading1"><text>Automatsko kreiranje zbirne fakture</text></para></header>
    <para><text>Iz stabla akcija otvoriti formu za zbirnu fakturu IF4.</text></para>
    <para><image src="img1.png"></image></para>
    <para><embedded-image>Qk0myxAAAAAAADYAAAAoAAAApAIAAJcBAAABACAAAAAAAPDKEAAAAAAAAAAAAAAAAAAAAAAA</embedded-image></para>
    <list type="ol">
      <li><text>Kliknite na Pretraži.</text></li>
      <li><text>Kliknite na Kreiraj fakturu.</text></li>
    </list>
  </body>
</topic>""",
        encoding="utf-8",
    )
    (hm / "Topics" / "Prazna_Tema.xml").write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<topic status="Under Construction">
  <title>Prazna</title>
  <body><para><text>Enter topic text here.</text></para></body>
</topic>""",
        encoding="utf-8",
    )
    (hm / "Topics" / "Draft_Tema.xml").write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<topic>
  <title>Draft</title>
  <body><para><text>Ovo ne sme da bude uključeno jer je privremeno isključeno.</text></para></body>
</topic>""",
        encoding="utf-8",
    )
    (hm / "Topics" / "Avio_Staro.xml").write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<topic>
  <title>Avio</title>
  <body><para><text>Staro neraspoređeno uputstvo koje preskačemo.</text></para></body>
</topic>""",
        encoding="utf-8",
    )

    out = tmp_path / "md_out"
    stats = convert_helpmanual(hm, out, overwrite=True)
    assert stats["files"] == 1
    assert stats["topics"] == 1
    assert stats["skipped_dupes"] == 1
    assert stats["skipped_stubs"] == 1
    assert stats["skipped_chapters"] == 1

    md = (out / "01-finansije.md").read_text(encoding="utf-8")
    assert "Automatsko kreiranje zbirne fakture" in md
    assert "1. Kliknite na Pretraži." in md
    assert "img1.png" not in md
    assert "Qk0myx" not in md
    assert "Enter topic text here" not in md
    assert "privremeno isključeno" not in md
    assert "neraspoređeno" not in md
