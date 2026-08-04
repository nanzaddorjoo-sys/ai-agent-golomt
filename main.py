from modules.unegui import run_agent


print("=" * 50)
print("        GOLOMT AI AGENT v0.2")
print("=" * 50)
print("✅ Python ажиллаж байна.")
print("✅ GOLOMT AI эхэллээ.")
print("")


try:
    run_agent()
except Exception as error:
    print("")
    print("❌ Алдаа гарлаа:")
    print(error)
    print("")
    input("Terminal хаахаас өмнө Enter дар: ")