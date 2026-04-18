function setupSelector(selector) {
  console.log("setupSelector connected");

  selector.addEventListener('change', e => {
    console.log('changed', e.target.value)
  });

  selector.addEventListener('mousedown', e => {
    console.log("mousedown: True");

    if (window.innerWidth >= 420) { // override look for non mobile
      e.preventDefault();

      // Check if the dropdown already exists to prevent duplicates
      if (selector.querySelector('.selector-options')) {
        return;
      }

      const select = selector.children[0];
      console.log("select:" + select.textContent);
      
      const dropDown = document.createElement('ul');
      dropDown.className = "selector-options";

      [...select.children].forEach(option => {
        const dropDownOption = document.createElement('li');
        dropDownOption.textContent = option.textContent;

        dropDownOption.addEventListener('mousedown', (e) => {
          e.stopPropagation();
          select.value = option.value;
          selector.value = option.value;
          
          // Dispatch events so other listeners know the value changed
          select.dispatchEvent(new Event('change', { bubbles: true }));
          selector.dispatchEvent(new Event('change', { bubbles: true }));
          
          dropDown.remove();
        });

        dropDown.appendChild(dropDownOption);
      });

      selector.appendChild(dropDown);

      // Handle click out to close the menu
      const handleOutsideClick = (event) => {
        if (!selector.contains(event.target)) {
          dropDown.remove();
          document.removeEventListener('click', handleOutsideClick);
        }
      };

      // Use a timeout to ensure the listener isn't triggered by the current click
      setTimeout(() => {
        document.addEventListener('click', handleOutsideClick);
      }, 0);
    }
  });
}