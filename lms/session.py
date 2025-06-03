class LectureSession:
    def __init__(self, subject_list, subject_name_lst, dict_lecture_week_link, valid_lecture_idx):
        self.subject_list = subject_list
        self.subject_name_lst = subject_name_lst
        self.dict_lecture_week_link = dict_lecture_week_link
        self.valid_lecture_idx = valid_lecture_idx

    def is_empty(self):
        return not self.valid_lecture_idx

    def print_valid_lectures(self):
        if self.valid_lecture_idx:
            print("\n\n<< Incomplete Online Lecture List >>\n")
            for i in self.valid_lecture_idx:
                print(f"   {i}. {self.subject_name_lst[i]}")