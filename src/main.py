
from note_manager import add_note

def main():
    print("===== StudyNotes =====")

    title = input("请输入笔记标题：")
    content = input("请输入笔记内容：")

    add_note(title, content)


if __name__ == "__main__":
    main()
