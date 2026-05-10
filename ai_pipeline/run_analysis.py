"""CLI tool to run AI analysis using Ollama on the local database."""
import sys
from database import DBConnection
from agents.partner_extractor import PartnerExtractor
from agents.memo_writer import MemoWriter

def main():
    if len(sys.argv) < 2:
        print("Usage: python run_analysis.py <TICKER_OR_ID>")
        sys.exit(1)

    ticker = sys.argv[1].upper()
    print(f"=== Starting AI Analysis for {ticker} ===")

    with DBConnection() as db:
        company = db.get_company(ticker)
        if not company:
            print(f"Error: Company {ticker} not found in database.")
            sys.exit(1)

        print(f"\n[1/3] Gathering data for {company['name']}...")
        news = db.get_company_news(company['id'])
        score = db.get_company_score(company['id']) or {}
        filings = db.get_company_filings(company['id'])

        text_corpus = company['description'] + " " + " ".join([n['summary'] for n in news])
        
        print("\n[2/3] Extracting partner relationships via Ollama...")
        try:
            extractor = PartnerExtractor()
            relationships = extractor.extract(company['name'], text_corpus)
            
            if relationships:
                print(f"  Found {len(relationships)} relationships:")
                for r in relationships:
                    print(f"   - {r['partner_name']} ({r['relation_type']}) - Conf: {r.get('confidence', 0)}")
                
                # Format for DB insertion
                db_rels = []
                for r in relationships:
                    db_rels.append({
                        "src_company_id": company['id'],
                        "dst_company_id": r['partner_name'].upper()[:10], # Stub ID for now
                        "relation_type": r['relation_type'],
                        "confidence": r.get('confidence', 0.8),
                        "evidence_text": r.get('evidence_text', 'AI extracted')
                    })
                # Uncomment to actually save to DB:
                # db.save_relationships(db_rels)
            else:
                print("  No relationships found or Ollama is offline.")
        except Exception as e:
             print(f"  Failed to connect to Ollama: {e}")

        print("\n[3/3] Generating Investment Memo via Ollama...")
        try:
            writer = MemoWriter()
            memo = writer.generate(company['name'], score, news, filings)
            print("\n" + "="*50)
            print(memo)
            print("="*50)
            
            # Save to DB
            db.save_memo(company['id'], memo)
            print("Memo saved to database successfully.")
        except Exception as e:
            print(f"  Failed to generate memo: {e}")

if __name__ == "__main__":
    main()
