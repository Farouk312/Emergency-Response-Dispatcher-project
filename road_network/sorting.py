def selection_sort(input_list):
    output_list = input_list.copy()
    n=len(output_list)
    for i in range(n):
        minIndex=i
        for j in range(i+1,n):
            if output_list[minIndex]>output_list[j]:
                minIndex=j
        temp=output_list[i]
        output_list[i]=output_list[minIndex]
        output_list[minIndex]=temp
    return output_list

def insertion_sort(input_list):
    output_list = input_list.copy()
    n = len(output_list)
    for i in range(1, n):
        if output_list[i] < output_list[i-1]:
            temp = output_list[i]
            j = i - 1
            while j >= 0 and output_list[j] > temp:
                output_list[j+1] = output_list[j]
                j -= 1
            output_list[j+1] = temp
    return output_list