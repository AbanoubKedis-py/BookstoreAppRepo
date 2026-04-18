function search_field(
  search_input,
  result_list,
  hidden_select,
  result_child_list_riceve_from_htmx,
) 
{
  const searchInput = document.getElementById(search_input);
  const resultsList = document.getElementById(result_list);
  const hiddenSelect = document.querySelector(hidden_select);
  const options = resultsList.querySelectorAll("li");

  // by default adding the hidden input value to the search input value, to prevent them from being empty on form invalid
  options.forEach((li) => {
    const val = li.getAttribute("data-value");
    const text = li.textContent;

      // Update visible input and hidden Django field
      if (val == hiddenSelect.value) {
        searchInput.value = text;
        hiddenSelect.value = val;
      }
      
  }); 
  // 1. Select the node that will be observed for mutations
  const resultChildListReceiveFromHtmx = document.getElementById(
    result_child_list_riceve_from_htmx,
  );
  // Mutation Event for child_result_list


  // 2. Options for the observer (which mutations to observe)
  const config = {
    attributes: true,
    childList: true,
    subtree: true,
    characterData: true,
  };

  // 3. Callback function to execute when mutations are observed
  const callback = (mutationList, observer) => {
    for (const mutation of mutationList) {
      if (mutation.type === "childList") {
        options[0].style.display = "none";
        // the the HTMX return the result it remove the old element (specifically the li of the result) to add the new values
        // so when observer trace that there are a different inside the result_child_list_riceve_from_htmx  div will do the nested to return the event to the elements
      }
    } 
  };

  // 4. Create and start the observer
  // const observer = new MutationObserver(callback);
  // observer.observe(resultChildListReceiveFromHtmx, config);

  // Show list on focus
  searchInput.addEventListener("focus", () => {
    resultsList.style.display = "block";
    options[0].style.display = "none";
  });

  // // Filter logic
  searchInput.addEventListener('input', function() {
      const searchTerm = this.value;
      // 1. Escape special characters (optional but recommended)
      const escapedTerm = searchTerm.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      // 2. Create Regex: \b means "word boundary", 'gi' means global and case-insensitive also support arabic
      const regex = new RegExp(`(?<!\\p{L})${escapedTerm}`, "giu");
      // 3. Use match() to find all occurrences or test() for a boolean
      options.forEach(li => {
          const text = li.textContent;
          // 3. Use match() to find all occurrences or test() for a boolean
          li.style.display = text.search(regex) ? 'none' :  'flex';
      });
  });
  searchInput.addEventListener("input", function () {
    if (this.value.length > 0) {
      options[0].style.display = "flex";
      setInterval(function(){options[0].style.display = "none";}, 200);
    } else {
      options[0].style.display = "none";
      hiddenSelect.value = "";
    }
  });


  // Selection logic
  options.forEach((li) => {
    li.addEventListener("click", function () {
      const val = this.getAttribute("data-value");
      const text = this.textContent;

      // Update visible input and hidden Django field
      searchInput.value = text;
      hiddenSelect.value = val;

      // Close list
      resultsList.style.display = "none";
      // manually trigger the input event, because it not trigger when the values inside the search field change
      searchInput.dispatchEvent(new Event('input'));
    });
  });

  // Close list when clicking outside
  document.addEventListener("click", function (e) {
    if (!searchInput.contains(e.target) && !resultsList.contains(e.target)) {
      resultsList.style.display = "none";
    }
  });
}
