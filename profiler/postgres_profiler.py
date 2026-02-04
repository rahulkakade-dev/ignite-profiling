import sqlalchemy as sa
import pandas as pd
from sqlalchemy import text


def profile_table(ds, table_name):
    if "." not in table_name:
        raise ValueError(f"Invalid table name: {table_name}")

    schema, table = table_name.split(".", 1)

    engine = sa.create_engine(
        f"postgresql://{ds['username']}:{ds['password']}@"
        f"{ds['host']}:{ds['port']}/{ds['database']}"
    )

    inspector = sa.inspect(engine)

    # Validate table exists
    if table not in inspector.get_table_names(schema=schema):
        raise ValueError(f"Table not found: {table_name}")

    columns_meta = inspector.get_columns(table, schema=schema)

    # Use SQLAlchemy text for safety
    query = text(f'SELECT * FROM "{schema}"."{table}" LIMIT 100000')

    df = pd.read_sql(query, engine)

    table_profile = {
        "table_name": table_name,
        "sampled_rows": len(df),
        "columns": []
    }

    for col in columns_meta:
        name = col["name"]

        if name not in df.columns:
            continue

        series = df[name]

        col_profile = {
            "name": name,
            "db_type": str(col["type"]),
            "null_percent": round(series.isna().mean() * 100, 2),
            "distinct_count": int(series.nunique(dropna=True))
        }

        if pd.api.types.is_numeric_dtype(series):
            col_profile.update({
                "min": float(series.min()) if not series.empty else None,
                "max": float(series.max()) if not series.empty else None,
                "mean": float(series.mean()) if not series.empty else None
            })
        else:
            col_profile["top_values"] = (
                series.value_counts(dropna=True)
                .head(5)
                .to_dict()
            )

        table_profile["columns"].append(col_profile)

    return table_profile