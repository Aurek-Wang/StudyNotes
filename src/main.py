
from note_manager import (
    add_note,
    list_notes,
    search_notes,
    delete_note
)


def main():
    while True:
        print("\n===== StudyNotes =====")
        print("1. 添加笔记")
        print("2. 查看笔记")
        print("3. 搜索笔记")
        print("4. 删除笔记")
        print("0. 退出程序")

        choice = input("请选择功能：")

        if choice == "1":
            title = input("请输入笔记标题：")
            print("请输入笔记内容，回车换行，单独输入 :done 后按回车保存。")
            lines = []
            while True:
                line = input()
                if line == ":done":
                    break
                lines.append(line)
            content = "\n".join(lines)
            add_note(title, content)

        elif choice == "2":
            list_notes()

        elif choice == "3":
            keyword = input("请输入搜索关键词：")
            search_notes(keyword)

        elif choice == "4":
            try:
                note_id = int(input("请输入笔记 ID："))
                delete_note(note_id)
            except ValueError:
                print("请输入有效的数字 ID！")

        elif choice == "0":
            print("感谢使用 StudyNotes！")
            break

        else:
            print("无效选项，请重新输入！")


if __name__ == "__main__":
    main()
