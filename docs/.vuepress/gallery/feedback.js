// Whether the feedback box is open is shared by its two entrances: the navbar item and the home footer.
import { ref } from 'vue'

export const wanted = ref(0) // goes up each time somebody asks for the box
export const openFeedback = () => wanted.value++
