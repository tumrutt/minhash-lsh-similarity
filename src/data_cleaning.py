import time
import polars as pl

# Regex precompiled for performance
RE_FROM = r"From:\s*([^\n\r]+)"
RE_TO = r"To:\s*([^\n\r]*)"
RE_CC = r"Cc:\s*([^\n\r]*)"
RE_BCC = r"Bcc:\s*([^\n\r]*)"
RE_SUBJECT = r"Subject:\s(.*)"
RE_EMAIL = r"\b@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"


def clean_expr(expr):
    return (
        expr
        .str.to_lowercase()
        .str.replace_all(r"[^a-z\s]+", " ")
        .str.replace_all(r"\s+", " ")
        .str.strip_chars()
    )


start = time.time()
df = pl.read_csv("../data/emails.csv", columns=["message"])
print(f"df read in {time.time() - start} seconds")

# Apply extraction using Polars' parallel map
start = time.time()
cleaned_df = df.select([
    clean_expr(
        pl.col("message").str.extract(RE_FROM, 1).fill_null("")
               .str.replace_all(RE_EMAIL, "")).alias("sender"),
    clean_expr(
            pl.col("message").str.extract(RE_TO, 1).fill_null("")
            .str.replace_all(RE_EMAIL, "")).alias("recipients"),
    clean_expr(
            pl.col("message").str.extract(RE_CC, 1).fill_null("")
            .str.replace_all(RE_EMAIL, "")).alias("ccs"),
    clean_expr(
            pl.col("message").str.extract(RE_BCC, 1).fill_null("")
            .str.replace_all(RE_EMAIL, "")).alias("bccs"),
    clean_expr(pl.col("message").str.extract(RE_SUBJECT, 1).fill_null("")).alias("subject"),
    clean_expr(pl.col("message").str.split_exact("\n\n", 1).struct.field("field_1")).alias("body")
]).with_columns([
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
            ]).select("message")

print(f"df cleaned in {time.time() - start} seconds")

print(cleaned_df)

