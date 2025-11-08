import polars as pl

# Regex precompiled for performance
RE_FROM = r"From:\s*([^\n\r]+)"
RE_TO = r"To:\s*([^\n\r]*)"
RE_CC = r"Cc:\s*([^\n\r]*)"
RE_BCC = r"Bcc:\s*([^\n\r]*)"
RE_SUBJECT = r"Subject:\s([^\n\r]*)"
RE_BODY = r"X-FileName:\s*.*\n\n((.|\s)*)"
RE_EMAIL = r"\b@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"


def clean_expr(expr):
    return (
        expr
        .str.to_lowercase()
        .str.replace_all(r"[^a-z\s]+", "")
        .str.replace_all(r"\s+", " ")
        .str.strip_chars()
    )


def clean_data(src_path, dst_path):
    df = pl.read_csv(src_path, columns=["message"])
    cleaned_df = df.select([
            pl.col("message").str.extract(RE_FROM, 1).fill_null("")
                   .str.replace_all(RE_EMAIL, "").alias("sender"),
            pl.col("message").str.extract(RE_TO, 1).fill_null("")
            .str.replace_all(RE_EMAIL, "").alias("recipients"),
            pl.col("message").str.extract(RE_CC, 1).fill_null("")
            .str.replace_all(RE_EMAIL, "").alias("ccs"),
            pl.col("message").str.extract(RE_BCC, 1).fill_null("")
            .str.replace_all(RE_EMAIL, "").alias("bccs"),
        pl.col("message").str.extract(RE_SUBJECT, 1).fill_null("").alias("subject"),
        pl.col("message").str.extract(RE_BODY, 1).fill_null("").alias("body")
    ]).with_columns([clean_expr(
                        pl.concat_str([
                            "sender",
                            pl.lit(" "),
                            "recipients",
                            pl.lit(" "),
                            "ccs",
                            pl.lit(" "),
                            "bccs",
                            pl.lit(" "),
                            "subject",
                            pl.lit(" "),
                            "body"
                        ]).alias("message")
                    )]).select("message")

    cleaned_df.write_csv(dst_path, include_header=False)
