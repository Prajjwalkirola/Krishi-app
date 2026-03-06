import 'package:flutter/material.dart';
import 'package:krishi_app/features/task/task_service.dart';
import 'package:krishi_app/features/task/task_model.dart';

class TaskScreen extends StatefulWidget {
  final int cropId;
  const TaskScreen({super.key, required this.cropId});

  @override
  State<TaskScreen> createState() => _TaskScreenState();
}

class _TaskScreenState extends State<TaskScreen> {
  final _taskService = TaskService();
  late Future<List<Task>> _tasksFuture;

  @override
  void initState() {
    super.initState();
    _tasksFuture = _taskService.getTasksByCrop(widget.cropId);
  }

  void _onTaskCompleted(Task task) {
    _taskService.markTaskAsComplete(task.id).then((_) {
      setState(() {
        _tasksFuture = _taskService.getTasksByCrop(widget.cropId);
      });
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Crop Tasks")),
      body: FutureBuilder<List<Task>>(
        future: _tasksFuture,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          } else if (snapshot.hasError) {
            return Center(child: Text('Error: ${snapshot.error}'));
          } else if (snapshot.hasData) {
            final tasks = snapshot.data!;
            return ListView.builder(
              itemCount: tasks.length,
              itemBuilder: (context, index) {
                final task = tasks[index];
                return CheckboxListTile(
                  title: Text(task.taskType),
                  subtitle: Text('Due: ${task.dueDate.toLocal().toString().split(' ')[0]}'),
                  value: task.completed,
                  onChanged: (bool? value) {
                    if (value == true) {
                      _onTaskCompleted(task);
                    }
                  },
                );
              },
            );
          } else {
            return const Center(child: Text('No tasks found.'));
          }
        },
      ),
    );
  }
}
