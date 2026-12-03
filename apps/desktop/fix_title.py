path = r"apps/desktop/src/app/jarvis/chat/ChatComposer.tsx"
s = open(path, encoding="utf-8").read()
old = "        }}\n      >"
new = ("        }}\n"
       "        title={isRecording ? \"Recording...\" : isListening ? \"Listening...\" : hasMicPermission ? \"Tap to speak\" : \"Enable microphone in Settings\"}\n"
       "      >")
count = s.count(old)
print("occurrences:", count)
assert count == 1, "expected exactly one match"
s = s.replace(old, new)
open(path, "w", encoding="utf-8").write(s)
print("patched title attribute back into ChatComposer button")
