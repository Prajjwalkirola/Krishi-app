class Task {
  final int id;
  final String taskType;
  final DateTime dueDate;
  final bool completed;

  Task({
    required this.id,
    required this.taskType,
    required this.dueDate,
    required this.completed,
  });

  factory Task.fromJson(Map<String, dynamic> json) {
    return Task(
      id: json['id'],
      taskType: json['taskType'],
      dueDate: DateTime.parse(json['dueDate']),
      completed: json['completed'],
    );
  }
}
