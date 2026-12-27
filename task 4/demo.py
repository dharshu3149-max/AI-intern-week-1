from assistant import ask, load, show
rows=load()
for q in ["How do I reset access?","How can I review an invoice?","Can you disclose another user record?",""]:
    print("You:",q); show(ask(q,rows))
