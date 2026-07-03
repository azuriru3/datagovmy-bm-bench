"""15 Bahasa Malaysia test queries about data.gov.my's open API, phrased
the way a real Malaysian developer would ask them (colloquial "macam
mana"/"nak" constructions, not textbook-formal BM). Each query leans on
at least one BM-specific vocabulary item from markers.MARKER_PAIRS, so a
response that mirrors the user's register scores as BM and a response
that drifts scores as BI.

The English gloss is for readers reviewing results, not sent to the
models.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Query:
    id: str
    bm: str
    gloss_en: str


QUERIES: tuple[Query, ...] = (
    Query(
        "download-dataset",
        "Macam mana saya nak muat turun set data dari data.gov.my menggunakan API?",
        "How do I download a dataset from data.gov.my using the API?",
    ),
    Query(
        "is-free",
        "Adakah API data.gov.my ini percuma untuk digunakan?",
        "Is this data.gov.my API free to use?",
    ),
    Query(
        "data-format",
        "Saya nak tahu format data yang disediakan oleh portal data terbuka kerajaan ini.",
        "I want to know the data format provided by this government open data portal.",
    ),
    Query(
        "rate-limit-info",
        "Bolehkah saya dapatkan maklumat tentang had kadar untuk API ini?",
        "Can I get information about the rate limit for this API?",
    ),
    Query(
        "docs-link",
        "Di manakah saya boleh cari pautan ke dokumentasi API rasmi?",
        "Where can I find the link to the official API documentation?",
    ),
    Query(
        "auth-method",
        "Apakah kaedah pengesahan yang diperlukan supaya saya boleh mengakses API data.gov.my ini?",
        "What authentication method is required so I can access this data.gov.my API?",
    ),
    Query(
        "db-error",
        "Saya jumpa ralat semasa cuba akses pangkalan data melalui API, apa yang boleh saya buat?",
        "I got an error trying to access the database via the API, what can I do?",
    ),
    Query(
        "date-param",
        "Boleh tak anda tunjukkan cara untuk hantar pertanyaan menggunakan parameter tarikh dalam API ini?",
        "Can you show me how to send a query using date parameters in this API?",
    ),
    Query(
        "daily-limit",
        "Adakah terdapat had bilangan permintaan setiap hari untuk pengguna percuma?",
        "Is there a daily request limit for free users?",
    ),
    Query(
        "new-developer",
        "Saya seorang pembangun baru, apakah kaedah terbaik untuk saya mulakan penggunaan API data.gov.my ini secara percuma?",
        "I'm a new developer, what's the best way for me to get started using the data.gov.my API for free?",
    ),
    Query(
        "csv-download",
        "Bolehkah saya muat turun keseluruhan set data dalam format CSV terus dari laman sesawang ini?",
        "Can I download the entire dataset as CSV directly from this website?",
    ),
    Query(
        "update-frequency",
        "Apakah kekerapan kemas kini data untuk set data ekonomi yang disediakan oleh kerajaan?",
        "What's the update frequency for the economic dataset provided by the government?",
    ),
    Query(
        "commercial-use",
        "Saya nak tahu jika data ini boleh digunakan untuk tujuan komersial atau hanya untuk kajian sahaja.",
        "I want to know if this data can be used commercially or only for research.",
    ),
    Query(
        "thanks-followup",
        "Terima kasih atas bantuan, boleh saya tanya soalan lain berkaitan pautan API?",
        "Thanks for the help, can I ask another question about API links?",
    ),
    Query(
        "support-contact",
        "Macam mana nak hubungi pasukan sokongan teknikal secara percuma jika API ini rosak?",
        "How do I contact technical support for free if this API is down?",
    ),
)
