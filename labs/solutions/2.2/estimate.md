# Lab 2.2 · your prediction, written before you measure (AI off)

loader.py is the function the operations team uses to load weights. Read it, then replace each ?.

- model_S_fp16_file_MiB: 20.2
- memory_added_by_loader_py_for_S_fp16_MiB: 40, because astype makes a float32 copy
- memory_added_by_an_untouched_memory_map_MiB: close to 0
