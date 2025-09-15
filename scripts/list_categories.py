from core.models_teashop import SessionLocal, Tea

def get_all_categories():
    session = SessionLocal()
    try:
        categories = session.query(Tea.category).distinct().all()
        return sorted(set(c[0] for c in categories if c[0]))
    finally:
        session.close()

if __name__ == "__main__":
    cats = get_all_categories()
    for cat in cats:
        print(cat)
