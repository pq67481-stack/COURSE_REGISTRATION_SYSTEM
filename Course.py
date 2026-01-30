class Course:
    def __init__(self, course_code, title, credits, prerequisite=None):
        self.course_code = course_code
        self.title = title
        self.credits = credits
        self.prerequisite = prerequisite


class CourseClass:
    def __init__(self, offering_id, course_code, schedule, capacity):
        self.offering_id = offering_id
        self.course_code = course_code
        self.schedule = schedule
        self.capacity = capacity
