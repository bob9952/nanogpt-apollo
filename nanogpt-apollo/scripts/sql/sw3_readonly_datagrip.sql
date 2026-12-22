-- ============================================================================
-- Apollo G5 (SW3) — Read-Only DataGrip / DBeaver SQL Script
-- ============================================================================
-- 100% READ-ONLY: Creates nothing and modifies nothing in SW3 PostgreSQL.
-- Uses your existing DataGrip / DBeaver connection (no password in Python/Git).
--
-- Two ways to use this file:
--   PART A — Live Inspection: run any single SELECT in DataGrip to inspect a
--            form, generate its Markdown summary directly in Postgres, or
--            search errors/tables/documents live.
--   PART B — Full Metadata Refresh: run each SELECT and export from DataGrip
--            (JSON or pipe-delimited TXT) into docs/slc001-data/, then run:
--              python scripts/build_sw3_db.py --overwrite
--              python scripts/generate_g5_docs.py --all-groups --output docs/g5-modules --overwrite
-- ============================================================================

-- Optional safety guard for your DataGrip session:
-- SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY;


-- ============================================================================
-- PART A: LIVE INSPECTION & DIRECT POSTGRES MARKDOWN GENERATION
-- ============================================================================

-- A1. Catalog of ALL G5 forms (derived live from p_wx_* schemas + s3.slc005)
WITH pwx AS (
    SELECT
        n.nspname AS schema_name,
        UPPER((regexp_match(n.nspname, '^p_wx_([a-z]{3}[0-9]{3}[a-z][0-9]{3})(pf?[0-9]+[a-z]*)$'))[1]) AS form_code,
        (regexp_match(n.nspname, '^p_wx_([a-z]{3}[0-9]{3}[a-z][0-9]{3})(pf?[0-9]+[a-z]*)$'))[2] AS block_suffix,
        COUNT(p.oid) AS fn_count
    FROM pg_namespace n
    LEFT JOIN pg_proc p ON p.pronamespace = n.oid
    WHERE n.nspname ~ '^p_wx_[a-z]{3}[0-9]{3}[a-z][0-9]{3}pf?[0-9]+[a-z]*$'
    GROUP BY n.nspname
),
form_titles AS (
    SELECT DISTINCT ON (UPPER(frm))
        UPPER(frm) AS form_code,
        dsc AS title_ser,
        webix_type
    FROM s3.slc005
    WHERE UPPER(lang) = 'SER' AND COALESCE(TRIM(dsc), '') <> ''
    ORDER BY UPPER(frm), CASE WHEN UPPER(ver) IN ('', 'BASE') THEN 1 ELSE 0 END, ver
)
SELECT
    LEFT(pwx.form_code, 3) AS module,
    pwx.form_code,
    COALESCE(ft.title_ser, '') AS title_ser,
    COALESCE(ft.webix_type, '') AS webix_type,
    STRING_AGG(pwx.schema_name, ', ' ORDER BY pwx.schema_name) AS schemas,
    SUM(pwx.fn_count) AS total_functions
FROM pwx
LEFT JOIN form_titles ft ON ft.form_code = pwx.form_code
GROUP BY LEFT(pwx.form_code, 3), pwx.form_code, ft.title_ser, ft.webix_type
ORDER BY module, pwx.form_code;


-- A2. Generate a live Markdown doc for ONE form (or remove the WHERE filter for ALL forms)
--     Replace 'LIT001M001' with any form code (e.g. 'CDC006M004', 'FCM008M004').
--     Tip: In DataGrip you can export the result column `markdown` directly.
WITH target_forms AS (
    SELECT DISTINCT
        UPPER((regexp_match(n.nspname, '^p_wx_([a-z]{3}[0-9]{3}[a-z][0-9]{3})pf?[0-9]+[a-z]*$'))[1]) AS form_code
    FROM pg_namespace n
    WHERE n.nspname ~ '^p_wx_[a-z]{3}[0-9]{3}[a-z][0-9]{3}pf?[0-9]+[a-z]*$'
      AND UPPER((regexp_match(n.nspname, '^p_wx_([a-z]{3}[0-9]{3}[a-z][0-9]{3})pf?[0-9]+[a-z]*$'))[1]) = 'LIT001M001'
),
titles AS (
    SELECT DISTINCT ON (UPPER(frm))
        UPPER(frm) AS form_code,
        dsc AS title_ser,
        webix_type
    FROM s3.slc005
    WHERE UPPER(lang) = 'SER' AND COALESCE(TRIM(dsc), '') <> ''
    ORDER BY UPPER(frm), CASE WHEN UPPER(ver) IN ('', 'BASE') THEN 1 ELSE 0 END, ver
),
blocks AS (
    SELECT
        UPPER((regexp_match(n.nspname, '^p_wx_([a-z]{3}[0-9]{3}[a-z][0-9]{3})pf?[0-9]+[a-z]*$'))[1]) AS form_code,
        n.nspname AS schema_name,
        STRING_AGG(p.proname, ', ' ORDER BY p.proname) AS fn_list,
        COUNT(p.oid) AS fn_count
    FROM pg_namespace n
    LEFT JOIN pg_proc p ON p.pronamespace = n.oid
    WHERE n.nspname ~ '^p_wx_[a-z]{3}[0-9]{3}[a-z][0-9]{3}pf?[0-9]+[a-z]*$'
    GROUP BY 1, 2
),
menus AS (
    SELECT
        UPPER(m.frm) AS form_code,
        STRING_AGG(
            DISTINCT format(
                '- `%s` (%s, ver=%s, code1=%s, code2=%s)',
                m.menu,
                COALESCE(NULLIF(TRIM(l11.dsc), ''), COALESCE(TRIM(m.dsc), '')),
                m.ver,
                COALESCE(m.code1, '!'),
                COALESCE(m.code2, '!')
            ),
            E'\n'
        ) AS menu_md
    FROM s3.slc002 m
    LEFT JOIN s3.slc011 l11
      ON l11.menu = m.menu
     AND l11.ver = m.ver
     AND UPPER(l11.lang) = 'SER'
    GROUP BY UPPER(m.frm)
),
fields AS (
    SELECT
        UPPER((regexp_match(LOWER(s.frm), '^wx_([a-z]{3}[0-9]{3}[a-z][0-9]{3})pf?[0-9]+[a-z]*$'))[1]) AS form_code,
        LOWER(s.frm) AS block_code,
        STRING_AGG(
            DISTINCT format('`%s` (%s%s)', s.field, COALESCE(NULLIF(TRIM(s.value), ''), COALESCE(TRIM(s.ttip), '')),
                            CASE WHEN COALESCE(TRIM(s.lov1), '') <> '' THEN ' [LOV ' || TRIM(s.lov1) || ']' ELSE '' END),
            ', '
        ) AS fields_md
    FROM s3.slc001 s
    WHERE LOWER(s.frm) ~ '^wx_[a-z]{3}[0-9]{3}[a-z][0-9]{3}pf?[0-9]+[a-z]*$'
      AND UPPER(s.lang) = 'SER'
      AND COALESCE(TRIM(s.attrib), '') <> '-'
    GROUP BY 1, 2
)
SELECT
    tf.form_code,
    format(
        E'# %s — %s (Apollo G5)\n\n'
        || E'- **Modul:** `%s` | **Webix tip:** `%s`\n\n'
        || E'## 1. Meniji (`s3.slc002`)\n\n%s\n\n'
        || E'## 2. Blokovi i funkcije (`pg_proc` + `s3.slc001`)\n\n%s\n',
        tf.form_code,
        COALESCE(t.title_ser, tf.form_code),
        LEFT(tf.form_code, 3),
        COALESCE(t.webix_type, '—'),
        COALESCE(mn.menu_md, '_Nema meni stavki._'),
        COALESCE(
            (
                SELECT STRING_AGG(
                    format(
                        E'### Šema `%s` (%s funkcija)\n- **Funkcije:** %s\n- **Aktivna `SLC001` polja:** %s',
                        b.schema_name,
                        b.fn_count,
                        COALESCE(b.fn_list, '—'),
                        COALESCE(f.fields_md, '—')
                    ),
                    E'\n\n'
                    ORDER BY b.schema_name
                )
                FROM blocks b
                LEFT JOIN fields f
                  ON f.form_code = b.form_code
                 AND f.block_code = REGEXP_REPLACE(b.schema_name, '^p_', '')
                WHERE b.form_code = tf.form_code
            ),
            '_Nema blokova._'
        )
    ) AS markdown
FROM target_forms tf
LEFT JOIN titles t ON t.form_code = tf.form_code
LEFT JOIN menus mn ON mn.form_code = tf.form_code
ORDER BY tf.form_code;


-- A3. Generalized map of ALL error/warning calls (mess.*) across ALL SW3 schemas -> s3.slc004
--     Extracts every mess.txt / mess.get_no_code_txt / mess.withoutmessagecodetxt call from pg_proc
--     and resolves its Serbian (fallback English) description from s3.slc004.
WITH calls AS (
    SELECT
        n.nspname AS caller_schema,
        CASE
            WHEN n.nspname ~ '^p_wx_[a-z]{3}[0-9]{3}[a-z][0-9]{3}pf?[0-9]+[a-z]*$'
            THEN UPPER((regexp_match(n.nspname, '^p_wx_([a-z]{3}[0-9]{3}[a-z][0-9]{3})'))[1])
            ELSE ''
        END AS form_code,
        p.proname AS caller_function,
        UPPER(m[1]) AS tp,
        UPPER(m[2]) AS mess
    FROM pg_proc p
    JOIN pg_namespace n ON n.oid = p.pronamespace
    CROSS JOIN LATERAL regexp_matches(
        p.prosrc,
        'mess\.(?:txt|get_no_code_txt|withoutmessagecodetxt)\s*\(\s*''([^'']+)''\s*,\s*''([^'']+)''\s*\)',
        'gi'
    ) AS m
    WHERE n.nspname LIKE 'p_wx_%'
       OR n.nspname IN (
           'fin', 'base_fin', 'func_and_proc', 'fs_lib2', 'fs_lib3',
           'salary', 'pkg_efaktura', 'elfiscal',
           'wx_lib1', 'wx_lib2', 'wx_lib3', 'wx_lib4', 'wx_lib5'
       )
),
best_msg AS (
    SELECT DISTINCT ON (UPPER(tp), UPPER(mess))
        UPPER(tp) AS tp,
        UPPER(mess) AS mess,
        dsc,
        lang,
        ver
    FROM s3.slc004
    WHERE UPPER(lang) IN ('SER', 'EN')
      AND COALESCE(TRIM(dsc), '') <> ''
    ORDER BY
        UPPER(tp),
        UPPER(mess),
        CASE WHEN UPPER(lang) = 'SER' THEN 0 ELSE 1 END,
        CASE WHEN UPPER(ver) IN ('', 'BASE') THEN 1 ELSE 0 END,
        ver
)
SELECT DISTINCT
    c.form_code,
    c.caller_schema,
    c.caller_function,
    c.tp,
    c.mess,
    COALESCE(bm.dsc, '') AS message_dsc,
    COALESCE(bm.ver, '') AS message_ver
FROM calls c
LEFT JOIN best_msg bm
  ON bm.tp = c.tp
 AND bm.mess = c.mess
ORDER BY c.form_code, c.caller_schema, c.caller_function, c.tp, c.mess;


-- ============================================================================
-- PART B: METADATA REFRESH QUERIES FOR scripts/build_sw3_db.py
-- ============================================================================
-- Run each query in DataGrip and export as JSON into docs/slc001-data/
-- (using the filename shown above each SELECT).
-- ============================================================================

-- 1. Save as: docs/slc001-data/scm004.json
SELECT * FROM s3.scm004 ORDER BY ver;

-- 2. Save as: docs/slc001-data/slc002.json
SELECT * FROM s3.slc002 ORDER BY menu, ver, code1, code2;

-- 3. Save as: docs/slc001-data/slc003_menus.json
SELECT * FROM s3.slc003 ORDER BY role, menu;

-- 4. Save as: docs/slc001-data/slc004_sw3_s3.json
SELECT * FROM s3.slc004 ORDER BY tp, mess, lang, ver;

-- 5. Save as: docs/slc001-data/slc005_sw3_s3.json
SELECT * FROM s3.slc005 ORDER BY frm, lang, ver;

-- 6. Save as: docs/slc001-data/slc009_sw3_s3.json
SELECT * FROM s3.slc009 ORDER BY tbl, lang, ver;

-- 7. Save as: docs/slc001-data/slc010_sw3_s3.json
SELECT * FROM s3.slc010 ORDER BY tbl, field, lang, ver;

-- 8. Save as: docs/slc001-data/slc011.json
SELECT * FROM s3.slc011 ORDER BY menu, ver, lang;

-- 9. Save as: docs/slc001-data/lov001.json
SELECT * FROM s3.lov001 ORDER BY queryid;

-- 10. Save as: docs/slc001-data/lov002.json
SELECT * FROM s3.lov002 ORDER BY lovid, sequ, columnid;

-- 11. Save as: docs/slc001-data/lov003.json
SELECT * FROM s3.lov003 ORDER BY lovid, queryid, bindname;

-- 12. Save as: docs/slc001-data/slc001_sw3.txt  (pipe-delimited or JSON; filtered to active G5 wx_* blocks)
SELECT frm, code1, code2, field, value, ver, tp, ttip, hint, attrib, lang, item_type, lov1
FROM s3.slc001
WHERE LOWER(frm) LIKE 'wx_%'
ORDER BY frm, field, lang, ver;

-- 13. Save as: docs/slc001-data/cdc001_sw3_sab.json  (replace sab with your reference company schema if needed)
SELECT * FROM sab.cdc001 ORDER BY doc;

-- 14. Save as: docs/slc001-data/cdc002_sw3_sab.json
SELECT * FROM sab.cdc002 ORDER BY doc, docmode;

-- 15. Save as: docs/slc001-data/cdc013_sw3_sab.json
SELECT * FROM sab.cdc013 ORDER BY docmode;

-- 16. Save as: docs/slc001-data/cdc012.json
SELECT docgrp, doc, docmode FROM sab.cdc012 ORDER BY docgrp, doc, docmode;
